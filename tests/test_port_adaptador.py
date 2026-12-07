"""Tests for port/adaptador.py: a runner receipt becomes the catalog entities that link it."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "port"))
import adaptador  # noqa: E402

RECIBO = {
    "ejecucion": "abc123", "encargo": "ENC-1", "cuenta": "codex-cloud-a", "entorno": "poc",
    "combo": "resumen-revisado", "combo_pedido": "latest", "combo_version": "v2",
    "cargado": {"skills/resumir-fuente": {"version": "v2", "sha256": "f" * 64}},
    "resumen": ["a [source:x]"], "revision": "approved", "ejecutor": "github-actions",
    "enlace_ejecucion": "https://github.com/o/r/actions/runs/1", "commit": "deadbeef",
    "inicio": "2026-12-07T21:00:00+00:00", "duplicado": False,
}


class AdaptadorTest(unittest.TestCase):
    def test_receipt_maps_to_linked_entities(self):
        ents = adaptador.entidades(RECIBO)
        by = {e["blueprint"]: e for e in ents}
        self.assertEqual(sorted(by), ["pc28_combo_version", "pc28_cuenta", "pc28_ejecucion",
                                      "pc28_encargo", "pc28_entorno", "pc28_evidencia"])
        run = by["pc28_ejecucion"]
        self.assertEqual(run["identifier"], "abc123")
        self.assertEqual(run["relations"], {"encargo": "enc-1", "cuenta": "codex-cloud-a", "entorno": "poc",
                                            "combo_version": "resumen-revisado-v2"})
        self.assertEqual(run["properties"]["estado"], "ok")
        self.assertEqual(run["properties"]["cargado"], RECIBO["cargado"])
        ev = by["pc28_evidencia"]
        self.assertEqual((ev["relations"], ev["properties"]["enlace"]),
                         ({"ejecucion": "abc123"}, RECIBO["enlace_ejecucion"]))

    def test_duplicate_receipt_maps_to_nothing(self):
        self.assertEqual(adaptador.entidades({**RECIBO, "duplicado": True}), [])

    def test_identifiers_are_port_safe(self):
        ents = adaptador.entidades({**RECIBO, "cuenta": "Cuenta A/B", "encargo": "ENC 1"})
        ids = {e["identifier"] for e in ents}
        self.assertIn("cuenta-a-b", ids)
        self.assertIn("enc-1", ids)

    def test_cli_dry_run_prints_entities_and_sends_nothing(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(RECIBO, f)
        env = {k: v for k, v in os.environ.items() if not k.startswith("PORT_")}
        p = subprocess.run([sys.executable, "-I", str(REPO / "port/adaptador.py"), "--seco", f.name],
                           capture_output=True, text=True, env=env)
        os.unlink(f.name)
        self.assertEqual((p.returncode, p.stderr), (0, ""))
        self.assertEqual(len(json.loads(p.stdout)), 6)

    def test_cli_without_credentials_fails_clearly(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("PORT_")}
        p = subprocess.run([sys.executable, "-I", str(REPO / "port/adaptador.py"), "/dev/null"],
                           capture_output=True, text=True, env=env)
        self.assertEqual(p.returncode, 2)
        self.assertEqual(p.stderr.strip(), "error: PORT_CLIENT_ID and PORT_CLIENT_SECRET are required")


if __name__ == "__main__":
    unittest.main()
