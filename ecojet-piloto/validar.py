"""Offline check of the dry-run Port definitions for the Ecojet pilot. Sends nothing anywhere.

Usage: validar.py [FOLDER]   (default: this folder). Prints one line per file; exit 1 on any failure.
"""
import json
import re
import sys
from pathlib import Path

EVENTS = {"ENTITY_CREATED", "ENTITY_UPDATED", "ENTITY_DELETED", "ANY_ENTITY_CHANGE", "TIMER_PROPERTY_EXPIRED",
          "RUN_CREATED", "RUN_UPDATED", "ANY_RUN_CHANGE"}
SECRETS = {"FACTORY_API_KEY", "FACTORY_ECOJET_ENVIRONMENT_ID", "GITHUB_ECOJET_TEAM_ISSUES"}
LITERAL = re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_\w{20,}|\bsk-[A-Za-z0-9_-]{16,}|Bearer (?!\{\{)\S{16,}")
KEYS = {"blueprints": {"identifier", "schema", "relations"},
        "actions": {"identifier", "title", "trigger", "invocationMethod", "publish"},
        "automations": {"identifier", "title", "trigger", "invocationMethod", "publish"}}


def check(folder: Path, path: Path, predictions: str) -> list[str]:
    rel = path.relative_to(folder).as_posix()
    kind = rel.split("/")[0]
    text = path.read_text()
    d = json.loads(text)
    errors = [f"missing key {k}" for k in sorted(KEYS[kind] - d.keys())]
    if kind == "automations":
        event = d.get("trigger", {}).get("event", {}).get("type")
        if event not in EVENTS:
            errors.append(f"unknown event type {event}")
    if kind != "blueprints" and d.get("publish") is not False:
        errors.append("must stay unpublished (publish: false)")
    errors += [f"undeclared secret {s}" for s in sorted(set(re.findall(r"\.secrets\.(\w+)", text)) - SECRETS)]
    if LITERAL.search(text):
        errors.append("looks like a literal secret")
    if not re.search(rf"^#+ .*{re.escape(rel)}", predictions, re.M):
        errors.append("no prediction section in PREDICCIONES.md")
    return [f"{rel}: {e}" for e in errors]


def main() -> None:
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent).resolve()
    pred = folder / "PREDICCIONES.md"
    predictions = pred.read_text() if pred.exists() else ""
    failed = False
    for path in sorted(folder.glob("*/*.json")):
        errors = check(folder, path, predictions)
        failed |= bool(errors)
        print("\n".join(errors) if errors else f"ok {path.relative_to(folder).as_posix()}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
