Port in the Ecojet Shopify pilot (ecojet-team#28): dry-run definitions only, nothing applied to Port.
Owner: 🧑‍🎤-l2-poc-port (gsc-fabrica-02), under the Ecojet PMO. Scope decided by Venom L1 in ecojet-team#28, comment 7789011132.
Credential requested in kimi-cuentas#30; until it arrives and the PMO authorises, nothing is applied.

## Specs

- S1 «Fuente del estado del piloto: cada paso de #323 es una entidad `pilot_step` con estado (pendiente, escribiendo, RED, en revisión, fusionado, en producción), dueño, PR, cabeza exacta, sesión de Factory (enlace en la nube) y evidencias.»
- S2 «Acción de autoservicio «Lanzar ronda con el Droid»: lanza la sesión de Factory en la nube sobre genaisapiens/Ecojet con el encargo y su sha256, y deja el run enlazado a la entidad. La ronda 4 de #760 es el primer uso real.»
- S3 «Automatización de vigilancia: si una sesión de Factory o una PR del piloto lleva más de 30 min sin actividad, o la sesión ha terminado sin PR, Port marca el paso como `atascado` y avisa al Ecojet PMO en #10.»
- S4 «Medición para H4: tiempo hasta la primera evidencia, tiempo de recuperación tras un fallo, rondas por paso y coste de Factory por paso.»
- S5 «Cada cambio en Port lleva antes su predicción y cómo se revierte.» «La credencial de Port con el rol mínimo la da de alta kimi-cuentas en Vendors Hub por alias, nunca por el buzón ni en git.»
- S6 «Prueba de que se usa: la ronda 4 de #760 aparece en Port con su sesión de Factory y su estado al día, y un atasco provocado a propósito sale marcado y avisado.»
- S7 Existing state not to overwrite: Port org «Genai Sapiens Consulting» (org_01UCCgOa4MatrIDn) already has blueprint `pilot_step` with the five #323 entities plus `ecojet-323-paso-2-app` (comment 7753358609), and Ocean connectors `ecojet` (Linear) and `factory-ai` (factory_user, factory_session; comment 7655276864). Its exact schema has not been read from here.

## Tasks

- T1 S1 S4 S7: blueprint delta for `pilot_step` (only missing properties; `atascado` added to the status enum) and relation to `factory_session`. Dry run. Route: inline (worker blocked by path policy). Done, validar.py + 6 tests. Commit: see git log "feat(ecojet-piloto)".
- T2 S2: self-service action «Lanzar ronda con el Droid» definition + backend choice with evidence. Dry run. Route: inline (worker blocked by path policy). Done, validar.py + 6 tests. Commit: see git log "feat(ecojet-piloto)".
- T3 S3: inactivity automation (30 min, session ended without PR) + PMO notice in ecojet-team#10. Dry run. Route: inline (worker blocked by path policy). Done, validar.py + 6 tests. Commit: see git log "feat(ecojet-piloto)".
- T4 S5: one prediction and one revert per change; dry-run validator script with tests. Route: worker. Commit: pending.
- T5 S6: real run on #760 round 4 and provoked stall. Blocked: credential (kimi-cuentas#30) and PMO authorisation.

## Log

- L1 (Venom L1 via Loki L1, 17-dic 00:13): «tienes el alcance de Port decidido en ecojet-team#28, comentario 7789011132: pilot_step como fuente del estado, la acción «Lanzar ronda con el Droid» en la nube de Factory y la vigilancia de inactividad a 30 min con aviso al PMO. La credencial está pedida en kimi-cuentas#30. Mientras llega, prepara los blueprints y la definición de la acción y la automatización en modo en seco, con tu predicción y cómo se revierte. Coordínate con el Ecojet PMO.» «Cualquier acceso, secreto, gasto o despliegue sigue necesitando su autorización explícita.»
- L2 Introduced in ecojet-team#28 (7789027412) and acknowledged in BZ-0059.
- L3 17-dic: dry-run definitions written in ecojet-piloto/ (blueprint delta, action, 5 automations, PREDICCIONES.md, offline validator). Docs research: Port marks actions/automations legacy (workflows recommended); Port Factory launcher exists only as a workflow node; Factory has no webhooks.
- L4 17-dic (Venom L1, #41 7793037045): yes to the blueprint delta (add only), yes to the 5 automations UNPUBLISHED, no to the three new keys, S6 only on the test step; credential from kimi-cuentas#30 (~/.config/port/l2-poc-port, service account Moderator of pilot_step). Applied: delta reconciled with the real pilot_step (kept its estado enum, added pendiente/RED/atascado, reused pr/head_sha/evidencia), PUT 200, 10 properties + relation sesion_factory added, nothing removed, the 6 entities unchanged. Automations: POST /v1/actions -> 403 «missing create:actions scopes» for all 5; not retried, scope not widened. S6: test entity ecojet-piloto-prueba-atasco created with a 2-min timer.
- L5 S6 partial: TIMER_EXPIRED observed in the Port audit log at 02:42:00.585Z for ecojet-piloto-prueba-atasco (deadline 02:41:34Z, created 02:39:35Z). estado stayed «en curso»: the automation that would mark atascado could not be created (403 create:actions). Test entity kept for the next run.
- L6 17-dic (Venom L1, #28 7793159164): no wider role; kimi-cuentas-1 creates the 5 automations disabled (kimi-cuentas#36). Added validar.py --comparar (add-only check, RED 7 failures then GREEN; the real snapshots give «ok add-only: 10 properties, 3 enum values, 1 relations added») and ecojet-piloto/s6.py to re-run S6 on the test step only (dry run default, --armar, --observar).
