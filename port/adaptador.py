"""Adapter from runner receipts to the Port catalog (blueprints in port/blueprints/).

  adaptador.py --seco RECIBO.json        print the entities, send nothing
  adaptador.py RECIBO.json               upsert them in Port
  adaptador.py --blueprints              create or update the PC-0028 blueprints

Credentials come only from PORT_CLIENT_ID and PORT_CLIENT_SECRET; PORT_API_URL picks the region
(default https://api.getport.io). A duplicate receipt maps to no entities, so a repeat changes nothing.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

BLUEPRINTS = Path(__file__).resolve().parent / "blueprints"
ORDEN = ["pc28_encargo", "pc28_cuenta", "pc28_entorno", "pc28_combo_version", "pc28_ejecucion", "pc28_evidencia"]


def ident(text: str) -> str:
    return re.sub(r"[^a-z0-9@_.:\\/=-]+", "-", text.lower()).replace("/", "-").strip("-")


def entidades(r: dict) -> list[dict]:
    if r.get("duplicado"):
        return []
    combo_id = ident(f"{r['combo']}-{r['combo_version']}")
    run_id = ident(r["ejecucion"])

    def e(bp, i, title, props=None, rel=None):
        return {"blueprint": bp, "identifier": i, "title": title, "properties": props or {}, "relations": rel or {}}

    ents = [
        e("pc28_encargo", ident(r["encargo"]), r["encargo"]),
        e("pc28_cuenta", ident(r["cuenta"]), r["cuenta"]),
        e("pc28_entorno", ident(r["entorno"]), r["entorno"]),
        e("pc28_combo_version", combo_id, f"{r['combo']} {r['combo_version']}",
          {"combo": r["combo"], "version": r["combo_version"]}),
        e("pc28_ejecucion", run_id, f"{r['encargo']} {r['combo_version']} {run_id}", {
            "estado": "ok", "simulado": False, "combo_pedido": r["combo_pedido"], "cargado": r["cargado"],
            "revision": r["revision"], "ejecutor": r["ejecutor"], "enlace_ejecucion": r.get("enlace_ejecucion"),
            "commit": r.get("commit"), "inicio": r["inicio"]},
          {"encargo": ident(r["encargo"]), "cuenta": ident(r["cuenta"]), "entorno": ident(r["entorno"]),
           "combo_version": combo_id}),
    ]
    if r.get("enlace_ejecucion"):
        ents.append(e("pc28_evidencia", f"{run_id}-recibo", f"Receipt {run_id}",
                      {"tipo": "recibo", "enlace": r["enlace_ejecucion"]}, {"ejecucion": run_id}))
    return ents


class Port:
    def __init__(self, cid: str, secret: str, base: str):
        self.base = base.rstrip("/")
        self.token = self._call("POST", "/v1/auth/access_token", {"clientId": cid, "clientSecret": secret},
                                auth=False)["accessToken"]

    def _call(self, method: str, path: str, body=None, auth=True):
        h = {"Content-Type": "application/json"}
        if auth:
            h["Authorization"] = "Bearer " + self.token
        req = urllib.request.Request(self.base + path, method=method, headers=h,
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            return json.loads(urllib.request.urlopen(req, timeout=30).read() or b"{}")
        except urllib.error.HTTPError as err:  # status and Port's message only; never the request headers
            raise SystemExit(f"error: Port {method} {path} -> {err.code} {err.read()[:300].decode(errors='replace')}")

    def blueprint(self, bp: dict):
        try:
            self._call("GET", f"/v1/blueprints/{bp['identifier']}")
            return self._call("PUT", f"/v1/blueprints/{bp['identifier']}", bp)
        except SystemExit as err:
            if "-> 404" not in str(err):
                raise
            return self._call("POST", "/v1/blueprints", bp)

    def entidad(self, e: dict):
        body = {k: e[k] for k in ("identifier", "title", "properties", "relations")}
        return self._call("POST", f"/v1/blueprints/{e['blueprint']}/entities?upsert=true&merge=true", body)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recibo", nargs="?")
    ap.add_argument("--seco", action="store_true", help="print the entities, send nothing")
    ap.add_argument("--blueprints", action="store_true", help="create or update the blueprints")
    a = ap.parse_args()
    if a.seco:
        print(json.dumps(entidades(json.loads(Path(a.recibo).read_text())), ensure_ascii=False, indent=1))
        return
    cid, secret = os.environ.get("PORT_CLIENT_ID"), os.environ.get("PORT_CLIENT_SECRET")
    if not (cid and secret):
        print("error: PORT_CLIENT_ID and PORT_CLIENT_SECRET are required", file=sys.stderr)
        sys.exit(2)
    port = Port(cid, secret, os.environ.get("PORT_API_URL", "https://api.getport.io"))
    if a.blueprints:
        for name in ORDEN:
            bp = json.loads((BLUEPRINTS / f"{name}.json").read_text())
            port.blueprint(bp)
            print(f"blueprint {name}: ok")
        return
    for e in entidades(json.loads(Path(a.recibo).read_text())):
        port.entidad(e)
        print(f"{e['blueprint']} {e['identifier']}: ok")


if __name__ == "__main__":
    main()
