"""S6 stall test, only on the test step `ecojet-piloto-prueba-atasco` (never on a real step).

  s6.py                    dry run: print what --armar would write; sends nothing
  s6.py --armar [MIN]      set the test step to «en curso» with the watch expiring in MIN minutes (default 2)
  s6.py --observar SINCE   read the test step and its audit log; verdict as JSON (SINCE = ISO time of --armar)

Pass (PREDICCIONES.md, S6): TIMER_EXPIRED after SINCE, estado «atascado» with estado_previo «en curso»,
and the notice in ecojet-team#10 (checked apart, it needs the GitHub key that is not authorised yet).
Credential: JSON {clientId, clientSecret} at PC28_PORT_CRED (default ~/.config/port/l2-poc-port).
"""
import datetime
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

PASO = "ecojet-piloto-prueba-atasco"
BASE = os.environ.get("PORT_API_URL", "https://api.port.io")
CRED = Path(os.environ.get("PC28_PORT_CRED", Path.home() / ".config/port/l2-poc-port"))


def call(method, path, body=None, token=None):
    h = {"Content-Type": "application/json", **({"Authorization": "Bearer " + token} if token else {})}
    req = urllib.request.Request(BASE + path, method=method, headers=h,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as err:  # status and Port's message only, never the headers
        return err.code, json.loads(err.read() or b"{}")


def token() -> str:
    if not CRED.is_file():
        sys.exit(f"error: no Port credential at {CRED}")
    c = json.loads(CRED.read_text())
    status, d = call("POST", "/v1/auth/access_token", {"clientId": c["clientId"], "clientSecret": c["clientSecret"]})
    if status != 200:
        sys.exit(f"error: Port auth returned {status}")
    return d["accessToken"]


def plan(minutes: int) -> dict:
    vence = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=minutes)
    return {"identifier": PASO, "properties": {"estado": "en curso", "estado_previo": None,
                                               "vigilancia_vence": vence.isoformat(timespec="seconds")}}


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print(json.dumps({"seco": True, "escribiria": plan(2)}, ensure_ascii=False))
        return
    if args[0] == "--armar":
        body = plan(int(args[1]) if len(args) > 1 else 2)
        status, d = call("PATCH", f"/v1/blueprints/pilot_step/entities/{PASO}", {"properties": body["properties"]},
                         token())
        print(json.dumps({"armado": status == 200, "status": status, "desde": datetime.datetime.now(
            datetime.timezone.utc).isoformat(timespec="seconds"), **body}, ensure_ascii=False))
        sys.exit(0 if status == 200 else 1)
    if args[0] == "--observar" and len(args) == 2:
        since, t = args[1], token()
        _, e = call("GET", f"/v1/blueprints/pilot_step/entities/{PASO}", token=t)
        _, a = call("GET", f"/v1/audit-log?entity={PASO}&blueprint=pilot_step&limit=50", token=t)
        props = e.get("entity", {}).get("properties", {})
        expired = [x["trigger"]["at"] for x in a.get("audits", [])
                   if x.get("action") == "TIMER_EXPIRED" and x.get("trigger", {}).get("at", "") >= since]
        verdict = {"timer_expired": expired, "estado": props.get("estado"), "estado_previo": props.get("estado_previo"),
                   "pasa_port": bool(expired) and props.get("estado") == "atascado"
                   and props.get("estado_previo") == "en curso",
                   "aviso_10": "comprobar aparte en ecojet-team#10"}
        print(json.dumps(verdict, ensure_ascii=False))
        sys.exit(0 if verdict["pasa_port"] else 1)
    sys.exit("usage: s6.py [--armar [MIN] | --observar SINCE]")


if __name__ == "__main__":
    main()
