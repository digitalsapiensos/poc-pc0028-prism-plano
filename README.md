# PC-0028: Prism control-plane PoC (synthetic)

Isolated test fixture for comparing Port, Cortex and OpsLevel as a control plane for Prism.
Synthetic data only: no client data, no secrets.

- `AGENTS.md` is the contract every agent follows here, and asks each pull request for a proof that it was loaded.
- `agentes/` author and reviewer, `skills/` two skills, versioned by folder (`v1`, `v2`...).
- `combos/vN/manifest.json` pins the agent and skill versions of a combo.
- `runner/ejecutar.py` runs the combo once and writes a receipt with the sha256 of every file it loaded.
  Same `--encargo` and `--clave` returns the existing receipt (`"duplicado": true`) instead of running again.
  `PC28_SIMULAR_FALLO=permiso|cuota` forces a failure labelled `"simulado": true` (exit 77 or 75).
- `.github/workflows/ejecutar-combo.yml` is the cloud runner a portal self-service action dispatches
  (`workflow_dispatch` only). It can be dispatched once it is on `main`.
- Plan and evidence: `odd/tasks/pc0028.md`.
- The workflow stores each new receipt on the `recibos` branch. A repeated request (same encargo and key)
  finds it there and stores nothing (`"duplicado": true`).
- Every push goes through `scripts/push-seguro.sh`: gitleaks over the full history and the working tree,
  no push on any finding. Scan log in `docs/escaneos.md`.

```
python3 -I runner/ejecutar.py --encargo ENC-1 --cuenta codex-cloud-a --entorno poc --combo latest --clave k1
python3 -m unittest tests.test_ejecutar
```
