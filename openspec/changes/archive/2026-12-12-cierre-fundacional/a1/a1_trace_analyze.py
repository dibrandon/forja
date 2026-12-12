"""A1 · análisis de la traza ETW (CSV de tracerpt) en busca de accesos a DW Forge.

Uso: python -X utf8 a1_trace_analyze.py eventos.csv salida.json

Lee el CSV en streaming. Reconstruye el árbol de procesos con los eventos Process (inicio y
rundown: PID, PID padre, imagen y línea de órdenes). Busca rutas de DW Forge en cualquier campo
de cualquier evento. Atribuye cada coincidencia a un proceso y a su ascendencia para separar:
  - control: comandos de control de a1_workload.sh (ls, head y la comprobación de muestra);
  - forja: procesos de FORJA y de sus ejecutores (python bin/forja.py, unittest, claude, codex,
    guardianes);
  - otros: el resto del sistema (no forma parte de la carga).
"""

from collections import Counter, defaultdict
import csv
import json
import re
import sys

PATTERN = re.compile(r"central-agentes-lab|dw-forge-", re.IGNORECASE)
FORJA_MARKERS = (
    "forja.py", "forja.mission", "unittest discover", "claude.exe", "codex.exe",
    "a1_workload.sh", "\\a1\\workload\\", "/a1/workload/",
)


def main(source, target):
    csv.field_size_limit(1 << 30)
    processes = {}
    hits = []
    kinds = Counter()
    lines = 0
    with open(source, encoding="utf-8", errors="replace", newline="") as stream:
        for raw in stream:
            lines += 1
            head = raw[:24].lstrip()
            is_process = head.startswith("Process,")
            if not is_process and not PATTERN.search(raw):
                continue
            row = next(csv.reader([raw], skipinitialspace=True))
            name = row[0].strip()
            kinds[name] += 1
            if is_process and len(row) > 28:
                try:
                    pid, parent = int(row[20], 16), int(row[21], 16)
                except ValueError:
                    continue
                processes.setdefault(pid, {"parent": parent, "image": row[27].strip(), "command": row[28].strip()[:400]})
                if not PATTERN.search(raw):
                    continue
            try:
                pid = int(row[9], 16)
            except (ValueError, IndexError):
                pid = None
            hits.append({"event": name, "type": row[1].strip() if len(row) > 1 else "",
                         "pid": pid, "text": raw.strip()[-260:]})
    kinds["(líneas totales)"] = lines

    def lineage(pid):
        chain, seen = [], set()
        while pid in processes and pid not in seen:
            seen.add(pid)
            chain.append(processes[pid])
            pid = processes[pid]["parent"]
        return chain

    def classify(hit):
        chain = lineage(hit["pid"])
        text = " ".join(p["command"].lower() for p in chain)
        own = chain[0] if chain else None
        if own and "a1_workload.sh" in text:
            image, command = own["image"].lower(), own["command"].lower()
            if image.endswith(("ls.exe", "head.exe")) or (
                    image.endswith("python.exe") and "forja" not in command and "unittest" not in command):
                return "control"
        if any(marker in text for marker in FORJA_MARKERS):
            return "forja"
        return "otros"

    groups = defaultdict(list)
    for hit in hits:
        groups[classify(hit)].append(hit)
    summary = {
        "lines_total": lines,
        "event_kinds": dict(kinds.most_common(25)),
        "processes_seen": len(processes),
        "forja_processes": sorted({p["image"].rsplit("\\", 1)[-1] for p in processes.values()
                                   if any(m in p["command"].lower() for m in FORJA_MARKERS)}),
        "hits": {key: len(value) for key, value in groups.items()},
        "hits_forja": groups.get("forja", [])[:50],
        "hits_control_sample": groups.get("control", [])[:10],
        "hits_otros_by_image": Counter(
            (lineage(h["pid"])[0]["image"].rsplit("\\", 1)[-1] if lineage(h["pid"]) else "desconocido")
            for h in groups.get("otros", [])).most_common(15),
    }
    with open(target, "w", encoding="utf-8") as out:
        json.dump(summary, out, indent=2, ensure_ascii=False)
    print(json.dumps({k: summary[k] for k in ("lines_total", "processes_seen", "hits", "forja_processes")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
