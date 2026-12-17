"""Offline check of the dry-run Port definitions for the Ecojet pilot. Sends nothing anywhere.

Usage: validar.py [FOLDER]   (default: this folder). Prints one line per file; exit 1 on any failure.
       validar.py --comparar BEFORE.json AFTER.json DELTA.json
           Checks that a blueprint change only added what the delta says: every previous property,
           enum value (same order), required entry and relation is kept identical. Exit 1 on any finding.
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


def compare(before: dict, after: dict, delta: dict) -> tuple[list[str], str]:
    errors = []
    bp, ap = before["schema"]["properties"], after["schema"]["properties"]
    for name, prop in bp.items():
        if name not in ap:
            errors.append(f"removed property {name}")
        elif "enum" in prop:
            if ap[name].get("enum", [])[:len(prop["enum"])] != prop["enum"]:
                errors.append(f"enum of {name} does not keep the previous values in order")
            if {k: v for k, v in ap[name].items() if k != "enum"} != {k: v for k, v in prop.items() if k != "enum"}:
                errors.append(f"changed property {name}")
        elif ap[name] != prop:
            errors.append(f"changed property {name}")
    if after["schema"].get("required") != before["schema"].get("required"):
        errors.append("required changed")
    for key in ("relations", "mirrorProperties", "calculationProperties", "aggregationProperties"):
        for name, value in (before.get(key) or {}).items():
            if (after.get(key) or {}).get(name) != value:
                errors.append(f"removed or changed {key} {name}")
    dp = delta["schema"]["properties"]
    for name in sorted(set(ap) - set(bp)):
        if name not in dp:
            errors.append(f"added property not in delta: {name}")
        elif ap[name] != dp[name]:
            errors.append(f"added property differs from delta: {name}")
    for name in sorted(n for n in dp if n not in bp and n not in ap):
        errors.append(f"delta property not added: {name}")
    enum_added = 0
    for name, spec in dp.items():
        if "_anadir_al_enum" not in spec:
            continue
        extra = ap.get(name, {}).get("enum", [])[len(bp.get(name, {}).get("enum", [])):]
        enum_added += len(extra)
        errors += [f"delta enum value not added to {name}: {v}" for v in spec["_anadir_al_enum"] if v not in extra]
        errors += [f"added enum value not in delta for {name}: {v}" for v in extra if v not in spec["_anadir_al_enum"]]
    br, ar, dr = before.get("relations") or {}, after.get("relations") or {}, delta.get("relations") or {}
    for name in sorted(set(ar) - set(br)):
        if name not in dr:
            errors.append(f"added relation not in delta: {name}")
        elif ar[name] != dr[name]:
            errors.append(f"added relation differs from delta: {name}")
    for name in sorted(set(dr) - set(ar)):
        errors.append(f"delta relation not added: {name}")
    added_props = len([n for n in set(ap) - set(bp) if n in dp])
    added_rels = len([n for n in set(ar) - set(br) if n in dr])
    return errors, f"ok add-only: {added_props} properties, {enum_added} enum values, {added_rels} relations added"


def main() -> None:
    if len(sys.argv) == 5 and sys.argv[1] == "--comparar":
        before, after, delta = (json.loads(Path(p).read_text()) for p in sys.argv[2:5])
        errors, summary = compare(before, after, delta)
        print("\n".join(errors) if errors else summary)
        sys.exit(1 if errors else 0)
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
