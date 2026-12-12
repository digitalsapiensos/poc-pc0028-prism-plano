"""Public-interface tests for runner/ejecutar.py (run it as a CLI, inspect stdout, exit code and receipts)."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RUNNER = REPO / "runner" / "ejecutar.py"


def run(cwd: Path, *args: str, env: dict | None = None):
    e = {k: v for k, v in os.environ.items() if not k.startswith("PC28_")}
    e.update(env or {})
    p = subprocess.run([sys.executable, "-I", str(RUNNER), "--repo", str(cwd), *args],
                       capture_output=True, text=True, env=e)
    return p.returncode, p.stdout, p.stderr


BASE = ["--encargo", "ENC-1", "--cuenta", "codex-cloud-a", "--entorno", "poc", "--clave", "k1"]


class EjecutarTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        # Start every test from the v1 state only, whatever versions the repo has published since.
        shutil.copytree(REPO / "datos", self.tmp / "datos")
        for v1 in [REPO / "combos/v1", *REPO.glob("agentes/*/v1"), *REPO.glob("skills/*/v1")]:
            shutil.copytree(v1, self.tmp / v1.relative_to(REPO))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def recibos(self):
        return sorted((self.tmp / "recibos").glob("*.json")) if (self.tmp / "recibos").exists() else []

    def publicar_v2(self):
        for rel in ("skills/resumir-fuente", "agentes/autor"):
            src = self.tmp / rel / "v1"
            dst = self.tmp / rel / "v2"
            shutil.copytree(src, dst)
            f = next(dst.iterdir())
            f.write_text(f.read_text().replace("version: v1", "version: v2") + "Changed in v2.\n")
        m = json.loads((self.tmp / "combos/v1/manifest.json").read_text())
        m.update(version="v2", agentes={"autor": "v2", "revisor": "v1"},
                 skills={"resumir-fuente": "v2", "revisar-citas": "v1"})
        (self.tmp / "combos/v2").mkdir()
        (self.tmp / "combos/v2/manifest.json").write_text(json.dumps(m))

    def test_run_writes_receipt_with_links_and_loaded_hashes(self):
        code, out, err = run(self.tmp, *BASE, "--combo", "latest")
        self.assertEqual((code, err), (0, ""))
        r = json.loads(out)
        self.assertEqual((r["encargo"], r["cuenta"], r["entorno"], r["combo_version"]),
                         ("ENC-1", "codex-cloud-a", "poc", "v1"))
        self.assertFalse(r["duplicado"])
        self.assertEqual(r["revision"], "approved")
        f = self.tmp / "skills/resumir-fuente/v1/SKILL.md"
        self.assertEqual(r["cargado"]["skills/resumir-fuente"],
                         {"version": "v1", "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
        self.assertEqual(len(self.recibos()), 1)

    def test_repeat_with_same_key_does_not_duplicate(self):
        run(self.tmp, *BASE, "--combo", "latest")
        first = self.recibos()[0].read_text()
        code, out, err = run(self.tmp, *BASE, "--combo", "latest")
        self.assertEqual((code, err), (0, ""))
        self.assertTrue(json.loads(out)["duplicado"])
        self.assertEqual(len(self.recibos()), 1)
        self.assertEqual(self.recibos()[0].read_text(), first)

    def test_latest_loads_v2_and_pinned_v1_still_loads_v1(self):
        self.publicar_v2()
        _, out2, _ = run(self.tmp, *BASE[:-1], "k2", "--combo", "latest")
        _, out1, _ = run(self.tmp, *BASE[:-1], "k3", "--combo", "v1")
        r2, r1 = json.loads(out2), json.loads(out1)
        self.assertEqual(r2["combo_version"], "v2")
        self.assertEqual(r2["cargado"]["skills/resumir-fuente"]["version"], "v2")
        self.assertEqual(r2["cargado"]["skills/revisar-citas"]["version"], "v1")
        self.assertEqual(r1["combo_version"], "v1")
        self.assertEqual(r1["cargado"]["agentes/autor"]["version"], "v1")

    def test_simulated_permission_and_quota_failures_leave_no_receipt(self):
        for fallo, want in (("permiso", 77), ("cuota", 75)):
            code, out, err = run(self.tmp, *BASE, "--combo", "latest", env={"PC28_SIMULAR_FALLO": fallo})
            self.assertEqual(code, want)
            self.assertEqual(out, "")
            self.assertEqual(json.loads(err), {"error": fallo, "simulado": True})
        self.assertEqual(self.recibos(), [])

    def test_listar_prints_combos_and_versions_without_running(self):
        self.publicar_v2()
        code, out, err = run(self.tmp, "--listar", env={"PC28_SIMULAR_FALLO": "permiso"})
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(json.loads(out), [
            {"combo": "resumen-revisado", "version": "v1",
             "agentes": {"autor": "v1", "revisor": "v1"},
             "skills": {"resumir-fuente": "v1", "revisar-citas": "v1"}},
            {"combo": "resumen-revisado", "version": "v2",
             "agentes": {"autor": "v2", "revisor": "v1"},
             "skills": {"resumir-fuente": "v2", "revisar-citas": "v1"}},
        ])
        self.assertEqual(self.recibos(), [])

    def test_run_without_listar_still_requires_its_arguments(self):
        code, out, err = run(self.tmp, "--encargo", "ENC-1")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("--cuenta", err)
        self.assertEqual(self.recibos(), [])

    def test_unknown_combo_version_fails_without_receipt(self):
        code, out, err = run(self.tmp, *BASE, "--combo", "v9")
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(err.strip(), "error: combo version v9 not found")
        self.assertEqual(self.recibos(), [])


if __name__ == "__main__":
    unittest.main()
