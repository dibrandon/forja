import json
import unittest
from unittest.mock import patch

from forja.mission import quota
from forja.quota import model


NOW = 1_800_000_000
HOUR = 60 * 60


def report(*windows, observed_at=NOW - 60, errors=(), provider="codex"):
    observation = model.Observation(
        provider, "fixture", observed_at, list(windows), errors=list(errors),
        details={"private": "no persistir"}, notes=["nota que no forma parte del veredicto"],
    )
    return {
        "schema": model.SCHEMA, "generated_at": model.iso(NOW), "stale_after_minutes": 30,
        "providers": [model.evaluate(observation, NOW, 30, reserve_percent=10)],
    }


def window(ident="codex:weekly", *, remaining=45, minutes=10080, observed_at=NOW - 60,
           resets_at=NOW + HOUR):
    used = None if remaining is None else 100 - remaining
    return model.Window(ident, used, resets_at, minutes, "codex", observed_at)


class MissionQuotaTests(unittest.TestCase):
    def admit(self, snapshot, policy=None, *, now=NOW):
        with patch.object(quota.service, "build_report", return_value=snapshot) as build:
            result = quota.admit("codex", policy if policy is not None else {}, offline=True, now=now)
        build.assert_called_once_with(providers=("codex",), offline=True, now=now)
        return result

    def test_accepts_observed_available_quota_and_preserves_auditable_metadata(self):
        weekly = window(remaining=30)
        daily = window("codex:daily", remaining=50, minutes=1440)
        snapshot = report(weekly, daily)
        result = self.admit(snapshot, {"codex": {
            "min_remaining_by_window": {"codex:daily": 50},
            "min_remaining_by_duration": {"10080": 30},
        }})
        self.assertEqual(result["code"], model.EXIT_OK)
        observed = result["observation"]
        self.assertEqual(observed["source"], "fixture")
        self.assertEqual(observed["observed_at"], model.iso(NOW - 60))
        self.assertEqual(observed["generated_at"], model.iso(NOW))
        self.assertEqual(observed["windows"][0]["remaining_percent"], 30)
        self.assertEqual(observed["windows"][0]["resets_at"], model.iso(NOW + HOUR))
        self.assertNotIn("private", json.dumps(result, allow_nan=False))
        self.assertNotIn("notes", observed)

    def test_base_reserve_and_exhaustion_cannot_be_lowered_by_mission(self):
        for remaining, reason in ((10, "reserva de QA"), (0, "cuota agotada")):
            with self.subTest(remaining=remaining):
                result = self.admit(report(window(remaining=remaining)), {"codex": {"weekly": 2}})
                self.assertEqual(result["code"], model.EXIT_INSUFFICIENT)
                self.assertIn(reason, result["reason"])

    def test_mission_threshold_applies_to_every_window_of_matching_duration(self):
        result = self.admit(report(window(), window("otro:weekly", remaining=29.9)), {
            "codex": {"weekly": 30, "min_remaining_by_duration": {"10080": 25}},
        })
        self.assertEqual(result["code"], model.EXIT_INSUFFICIENT)
        self.assertIn("otro:weekly: mínimo de misión 30 %", result["reason"])

    def test_window_required_by_duration_or_id_cannot_be_assumed(self):
        for limits in ({"min_remaining_by_window": {"codex:primary": 30}},
                       {"min_remaining_by_duration": {"300": 30}}):
            with self.subTest(limits=limits):
                result = self.admit(report(window()), {"codex": limits})
                self.assertEqual(result["code"], model.EXIT_UNKNOWN)
                self.assertIn("ventana exigida ausente", result["reason"])

    def test_unknown_stale_expired_and_observation_errors_have_distinct_reasons(self):
        cases = (
            (report(window(remaining=None)), {}, NOW, "porcentaje restante desconocido"),
            (report(window(), observed_at=None), {}, NOW, "fecha de observación desconocida"),
            (report(window(), observed_at=NOW - HOUR), {}, NOW, "dato antiguo"),
            (report(window()), {"codex": {"stale_after_minutes": 1}}, NOW + 1, "dato antiguo"),
            (report(window(observed_at=NOW - HOUR)), {}, NOW, "dato antiguo en la ventana"),
            (report(window(resets_at=NOW + 1)), {}, NOW + 1, "reinicio vencido"),
            (report(window(), errors=["error con ruta privada"]), {}, NOW, "error al observar"),
        )
        for snapshot, policy, now, reason in cases:
            with self.subTest(reason=reason):
                result = self.admit(snapshot, policy, now=now)
                self.assertEqual(result["code"], model.EXIT_UNKNOWN)
                self.assertIn(reason, result["reason"])
                self.assertNotIn("ruta privada", json.dumps(result))

    def test_mission_cannot_extend_monitor_freshness(self):
        result = self.admit(report(window(), observed_at=NOW - HOUR), {
            "codex": {"stale_after_minutes": 120},
        })
        self.assertEqual(result["code"], model.EXIT_UNKNOWN)
        self.assertIn("dato antiguo", result["reason"])

    def test_invalid_policy_blocks_before_contacting_provider(self):
        for policy in (
            {"coedx": {}}, {"codex": {"weekly": True}}, {"codex": {"stale_after_minutes": 0}},
            {"codex": {"min_remaining_by_duration": {"7d": 20}}},
        ):
            with self.subTest(policy=policy), patch.object(quota.service, "build_report") as build:
                self.assertEqual(quota.admit("codex", policy)["code"], model.EXIT_UNKNOWN)
                build.assert_not_called()

    def test_monitor_failure_and_wrong_provider_cannot_authorize(self):
        with patch.object(quota.service, "build_report", side_effect=PermissionError("ruta privada")):
            self.assertEqual(quota.admit("codex", {}), {
                "code": model.EXIT_UNKNOWN, "reason": "falló la consulta a Quota Monitor",
                "observation": {"provider": "codex"},
            })
        result = self.admit(report(window(), provider="claude"))
        self.assertEqual(result["code"], model.EXIT_UNKNOWN)
        self.assertIn("respuesta de Quota Monitor inválida", result["reason"])

    def test_invalid_quota_data_still_produces_persistible_evidence(self):
        snapshot = report(window())
        snapshot["providers"][0]["windows"][0]["remaining_percent"] = float("nan")
        result = self.admit(snapshot)
        self.assertEqual(result["code"], model.EXIT_UNKNOWN)
        self.assertIsNone(result["observation"]["windows"][0]["remaining_percent"])
        json.dumps(result, allow_nan=False)
