from datetime import datetime, timezone
import os
from pathlib import Path
from unittest.mock import patch

from forja.mission import MissionError
from forja.mission.db import mission_transaction, private_directory
from forja.mission.report import _snapshot, mission_report, render_report
from forja.mission.state import Outcome
from tests.test_mission_state import MISSION, StoreFixture


_PRIVATE = "MARCADOR-PRIVADO"
_OBSERVED_AT = "2026-12-11T12:00:00+00:00"
_NOW = datetime(2026, 12, 11, 13, tzinfo=timezone.utc)


class MissionReportTest(StoreFixture):
    def setUp(self):
        super().setUp()
        self.add(
            self.task("Fuente", agent="codex", idempotent=True, max_attempts=2,
                      outputs=[("nota *<b>\n", "a/fuente [1].txt")]),
            self.task("Vetada", agent="codex", root="b", depends_on=["Fuente"]),
            self.task("Pendiente", agent="claude", depends_on=["Vetada"]),
        )
        ref = self.reference("nota *<b>\n", "a/fuente [1].txt")
        artifact = self.project / ref.path
        quota = {
            "code": 0,
            "observation": {
                "provider": "codex",
                "source": "codex-appserver",
                "observed_at": _OBSERVED_AT,
                "freshness": "fresh",
                "details": _PRIVATE,
                "windows": [{
                    "id": "weekly", "duration_minutes": 10080, "remaining_percent": 45,
                    "resets_at": "2026-12-12T12:00:00+00:00", "observed_at": _OBSERVED_AT,
                }],
            },
        }
        with self.store.runner(allow_codex=("Fuente",)) as cycle:
            permit = cycle.claim("Fuente", quota={"code": 0})
            self.assertEqual(self.finish(permit, Outcome(False, True, _PRIVATE, exit_code=7)), "pending")
        with self.store.runner(allow_codex=("Fuente", "Vetada")) as cycle:
            permit = cycle.claim("Fuente", quota=quota, process_receipt=f"{_PRIVATE}.receipt")
            usage = {
                "input_tokens": 12, "cached_input_tokens": 7, "output_tokens": 0,
                "source": "codex-jsonl", "stderr": _PRIVATE, "raw": _PRIVATE,
            }
            self.assertEqual(self.finish(permit, Outcome(True, True, _PRIVATE, evidence=(ref,), usage=usage)), "completed")
            self.assertIsNone(cycle.claim("Vetada", quota={"code": 1, "source": "codex-jsonl", "errors": [_PRIVATE]}))
        artifact.write_text(_PRIVATE, encoding="utf-8")

    def test_renders_states_provenance_observations_and_redacts_payloads(self):
        before = self.db.read_bytes()
        with patch("forja.quota.service.build_report", side_effect=AssertionError("consulta a proveedor")):
            with self.store.read() as conn:
                seq = conn.execute("SELECT MAX(seq) FROM event").fetchone()[0]
                snapshot = _snapshot(conn)
            report = render_report(snapshot, now=_NOW)
        self.assertIn(f"secuencia de eventos {seq}", report)
        self.assertIn("UTC 2026-12-11T13:00:00+00:00", report)
        self.assertIn("«Misión activa» en handoff.md", report)
        self.assertIn("Fuente · completed", report)
        self.assertIn("Vetada · blocked", report)
        self.assertIn("Pendiente · pending", report)
        self.assertIn("Predecesoras · Vetada (blocked)", report)
        self.assertIn("Causa del bloqueo · quota", report)
        self.assertIn("Intento 1", report)
        self.assertIn("Intento 2", report)
        self.assertIn("entrada 12, entrada en caché 7, salida 0, razonamiento desconocido", report)
        self.assertIn(f"observación {_OBSERVED_AT}", report)
        self.assertIn("restante 45 %", report)
        self.assertIn("veredicto 1 insuficiente", report)
        self.assertIn("instantánea histórica", report)
        self.assertIn("obsoleta (digest&#95;distinto)", report)
        self.assertIn("a/fuente &#91;1&#93;.txt", report)
        self.assertIn("nota &#42;&#60;b&#62;", report)
        self.assertIn("Detalle del intento · [redactado]", report)
        self.assertNotIn(_PRIVATE, report)
        self.assertNotIn("<b>", report)
        self.assertNotIn(str(self.project), report)
        self.assertEqual(self.db.read_bytes(), before)

    def test_snapshot_sequence_distinguishes_older_report(self):
        with self.store.read() as conn:
            before = _snapshot(conn)
        snapshot = render_report(before, now=_NOW)
        self.store.set_paused(True, _PRIVATE)
        with self.store.read() as conn:
            seq = conn.execute("SELECT MAX(seq) FROM event").fetchone()[0]
            after = _snapshot(conn)
        newer = render_report(after, now=_NOW)
        self.assertIn("Admisión · sin pausa", snapshot)
        self.assertIn(f"#{seq} ·", newer)
        self.assertNotIn(f"#{seq} ·", snapshot)
        self.assertIn("Admisión · en pausa", newer)
        self.assertNotIn(_PRIVATE, newer)

    def test_writes_atomically_to_private_directory_with_rollback_on_error(self):
        private = private_directory(self.db)
        output = private / "direccion.md"
        real_replace = os.replace
        replacements = []

        def verify_replace(source, target):
            self.assertEqual(Path(source).parent, private)
            self.assertEqual(target, output)
            replacements.append(Path(source).read_text(encoding="utf-8"))
            if len(replacements) == 1:
                self.assertFalse(output.exists())
            else:
                self.assertEqual(output.read_text(encoding="utf-8"), replacements[0])
            real_replace(source, target)

        with patch("forja.mission.report.os.replace", side_effect=verify_replace):
            first = mission_report(self.store, output="direccion.md")
            self.store.set_paused(True, "pausa")
            second = mission_report(self.store, output=output)
        self.assertEqual(replacements, [first, second])
        self.assertEqual(output.read_text(encoding="utf-8"), second)
        with patch("forja.mission.report.os.replace", side_effect=OSError("fallo inyectado")):
            with self.assertRaisesRegex(OSError, "fallo inyectado"):
                mission_report(self.store, output=output)
        self.assertEqual(output.read_text(encoding="utf-8"), second)
        self.assertEqual(sorted(p.name for p in private.glob("*.md")), ["direccion.md"])
        self.assertEqual(list(private.glob(".informe-*")), [])

    def test_rejects_non_private_or_non_markdown_outputs(self):
        for path in (self.project / "handoff.md", "../fuera.md", "captura.json", self.db):
            with self.subTest(path=path), self.assertRaises(MissionError):
                mission_report(self.store, output=path)
        self.assertFalse((self.db.parent / "fuera.md").exists())

    def test_cannot_replace_canonical_handoff_even_under_private_directory(self):
        handoff = private_directory(self.db) / "handoff.md"
        handoff.write_text("# Misión activa", encoding="utf-8")
        with mission_transaction(self.db, MISSION) as conn:
            conn.execute("UPDATE mission SET project_root = ?, handoff_path = ?",
                         (str(self.root), str(handoff)))
        with self.assertRaisesRegex(MissionError, "archivo de misión"):
            mission_report(self.store, output=handoff)
        self.assertEqual(handoff.read_text(encoding="utf-8"), "# Misión activa")
