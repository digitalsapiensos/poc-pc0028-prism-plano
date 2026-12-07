# Port side of PC-0028

- `blueprints/` six blueprints: encargo, account (alias), environment, combo version, run, evidence.
  A run links encargo, account, environment and the combo version it really loaded; evidence links the run.
- `adaptador.py` turns a runner receipt into those entities and upserts them (`--seco` prints them only).
  This is our own adapter code: in the matrix, catalog writes count as «adaptador», not «nativo».
- The self-service action is created once access exists, through Port's GitHub integration
  (`INTEGRATION_ACTION`, `dispatch_workflow`, with the integration `installationId`), with inputs that match
  the workflow inputs (encargo, cuenta, entorno, combo, clave, simular_fallo). Its exact JSON is written
  down here after the first real creation, not before.

Credentials only as `PORT_CLIENT_ID` and `PORT_CLIENT_SECRET` (environment or GitHub secrets). Never in git.
