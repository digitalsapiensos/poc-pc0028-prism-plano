"""Run the author/reviewer combo once and write a receipt that proves which versions were loaded.

The receipt id derives from (encargo, clave), so repeating a request with the same key returns the
existing receipt instead of creating a second run. Exit codes: 0 ok, 2 bad input, 75 quota, 77 permission.
PC28_SIMULAR_FALLO=permiso|cuota forces a failure that is labelled as simulated in its error output.
--listar prints the available combos and their pinned versions as JSON and runs nothing.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path

FALLOS = {"permiso": 77, "cuota": 75}


def fail(code: int, payload) -> None:
    print(payload if isinstance(payload, str) else json.dumps(payload), file=sys.stderr)
    sys.exit(code)


def combo_versions(repo: Path) -> list[str]:
    return sorted((p.name for p in (repo / "combos").iterdir() if re.fullmatch(r"v\d+", p.name)),
                  key=lambda v: int(v[1:]))


def list_combos(repo: Path) -> list[dict]:
    combos = []
    for version in combo_versions(repo):
        path = repo / "combos" / version / "manifest.json"
        if path.is_file():
            m = json.loads(path.read_text())
            combos.append({k: m[k] for k in ("combo", "version", "agentes", "skills")})
    return combos


def resolve_combo(repo: Path, wanted: str) -> dict:
    versions = combo_versions(repo)
    version = versions[-1] if wanted == "latest" and versions else wanted
    path = repo / "combos" / version / "manifest.json"
    if not path.is_file():
        fail(2, f"error: combo version {wanted} not found")
    return json.loads(path.read_text())


def load(repo: Path, combo: dict) -> tuple[dict, dict]:
    loaded, texts = {}, {}
    for kind, fname in (("agentes", "AGENT.md"), ("skills", "SKILL.md")):
        for name, version in combo[kind].items():
            data = (repo / kind / name / version / fname).read_bytes()
            loaded[f"{kind}/{name}"] = {"version": version, "sha256": hashlib.sha256(data).hexdigest()}
            texts[f"{kind}/{name}"] = data.decode()
    return loaded, texts


def author(source: str) -> list[str]:
    lines = source.splitlines()
    sid = lines[0].removeprefix("id:").strip()
    return [f"{line} [source:{sid}]" for line in lines[1:4]]


def review(summary: list[str]) -> str:
    return "approved" if summary and all(re.search(r"\[source:[^\]]+\]$", s) for s in summary) else "changes_requested"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--listar", action="store_true", help="print the available combos as JSON and exit")
    ap.add_argument("--encargo")
    ap.add_argument("--cuenta", help="account alias, never the account itself")
    ap.add_argument("--entorno")
    ap.add_argument("--combo", default="latest", help="combo version (v1, v2...) or latest")
    ap.add_argument("--clave", help="idempotency key of the request")
    ap.add_argument("--fuente", default="datos/fuente-001.txt")
    a = ap.parse_args()
    repo = Path(a.repo)

    if a.listar:
        print(json.dumps(list_combos(repo), ensure_ascii=False))
        return
    # Required only for a run, so they are checked here instead of with required=True.
    missing = [f"--{n}" for n in ("encargo", "cuenta", "entorno", "clave") if getattr(a, n) is None]
    if missing:
        ap.error(f"the following arguments are required: {', '.join(missing)}")

    fallo = os.environ.get("PC28_SIMULAR_FALLO")
    if fallo in FALLOS:
        fail(FALLOS[fallo], {"error": fallo, "simulado": True})

    rid = hashlib.sha256(f"{a.encargo}\0{a.clave}".encode()).hexdigest()[:16]
    out = repo / "recibos" / f"{rid}.json"
    if out.exists():
        receipt = json.loads(out.read_text())
        print(json.dumps({**receipt, "duplicado": True}))
        return

    combo = resolve_combo(repo, a.combo)
    loaded, _ = load(repo, combo)
    summary = author((repo / a.fuente).read_text())
    receipt = {
        "ejecucion": rid,
        "encargo": a.encargo,
        "cuenta": a.cuenta,
        "entorno": a.entorno,
        "combo": combo["combo"],
        "combo_pedido": a.combo,
        "combo_version": combo["version"],
        "cargado": loaded,
        "resumen": summary,
        "revision": review(summary),
        "ejecutor": os.environ.get("PC28_EJECUTOR", "local"),
        "enlace_ejecucion": os.environ.get("PC28_ENLACE_EJECUCION"),
        "commit": os.environ.get("GITHUB_SHA"),
        "inicio": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "duplicado": False,
    }
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(receipt, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(receipt, ensure_ascii=False))


if __name__ == "__main__":
    main()
