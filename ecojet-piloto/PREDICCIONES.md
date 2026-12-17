# Port en el piloto de Ecojet: predicciones y reversión, en seco

Alcance: ecojet-team#28, comentario 7789011132. Especificación: `odd/tasks/ecojet-port-piloto.md`.
Nada de esto está aplicado en Port. Cada pieza se aplica solo con la credencial de kimi-cuentas#30 y con el sí
explícito del Ecojet PMO a esa pieza. Las predicciones se escriben antes de aplicar y no se corrigen después:
se comparan tal como están.

Lo marcado `_inferido` en cada JSON no está en la documentación oficial leída el 17-dic. Se comprueba al aplicar
y, si falla, se anota como fallo de la predicción.

## blueprints/pilot_step.delta.json

*Ajuste del 17-dic, antes de aplicar:* el `pilot_step` real ya tenía `estado` con [bloqueado, en curso, en revisión, fusionado, desplegado, aceptado], `pr`, `head_sha` y `evidencia`. Se conservan y solo se añaden `pendiente`, `RED` y `atascado` al estado; «escribiendo» pasa a ser «en curso» y «en producción», «desplegado». La predicción de abajo no cambia.

- **Predicción:** al leer el `pilot_step` real, le faltan casi todas estas propiedades. Tras añadirlas, las seis
  entidades actuales siguen igual, con las propiedades nuevas vacías, y el estado `atascado` aparece en el
  selector de estado.
- **Observable:** `GET /v1/blueprints/pilot_step` antes y después; diff limitado a las claves añadidas.
- **Reversión:** guardar antes el JSON completo del blueprint y, para revertir, volver a escribirlo tal cual
  (`PUT /v1/blueprints/pilot_step` con la copia). No se borra ninguna entidad.

## actions/lanzar-ronda-droid.json

- **Predicción:** desde la página de un paso aparece «Lanzar ronda con el Droid». Al lanzarla con el encargo de
  la ronda 4 de Ecojet#760 y su sha256, Factory responde 202 con `sessionId`, y el run de Port queda en SUCCESS
  con la respuesta guardada. La sesión trabaja sobre genaisapiens/Ecojet porque lo fija el entorno de Factory,
  no la acción.
- **Observable:** run en `/v1/actions/runs?action=pilot_lanzar_ronda_droid` con `response.sessionId`; la sesión
  aparece en `factory_session` tras el siguiente resync.
- **Reversión:** `DELETE /v1/actions/pilot_lanzar_ronda_droid`. Una sesión de Factory ya lanzada no se revierte
  desde Port: se para en Factory y su coste queda anotado.

## automations/enlazar-sesion-tras-lanzar.json

- **Predicción:** el run anterior pone el paso en `en curso`, con `sesion_factory_id` y `vigilancia_vence`
  a unos 30 minutos. Riesgo principal: que el mapeo no acepte `now | todate` o que la respuesta del run no esté
  en el evento.
- **Observable:** cambio en el registro de cambios de la entidad con esos tres campos.
- **Reversión:** `DELETE /v1/automations/enlazar_sesion_tras_lanzar` (o despublicarla) y restaurar los campos
  del paso con su valor anterior, que queda en el registro de cambios.

## automations/renovar-vigilancia.json

- **Predicción:** **falla en la primera versión.** Sospecho que el identificador por búsqueda no se acepta en
  `UPSERT_ENTITY`. Si falla, la vigilancia la renueva `port/adaptador.py` en un sondeo; en la matriz cuenta como
  «adaptador».
- **Observable:** tras un resync con actividad nueva, `vigilancia_vence` del paso avanza.
- **Reversión:** borrar o despublicar `renovar_vigilancia`.

## automations/marcar-atascado-por-tiempo.json

- **Predicción:** al vencer el temporizador de un paso activo, Port emite «Timer Expired» y el paso pasa a
  `atascado`, con `estado_previo` guardado.
- **Observable:** evento en el registro de cambios y estado nuevo de la entidad.
- **Reversión:** borrar o despublicar `marcar_atascado_por_tiempo` y devolver el estado anterior al paso.

## automations/marcar-atascado-sin-pr.json

- **Predicción:** depende de lo mismo que `renovar-vigilancia`, así que también la doy por fallida en la primera
  versión. Además, no puede comprobar la PR en la condición: puede marcar atascado un paso que sí tiene PR.
  Por eso el aviso dice «comprobar PR».
- **Observable:** sesión que pasa a `idle` con `completedAt`, seguida del cambio de estado del paso.
- **Reversión:** borrar o despublicar `marcar_atascado_sin_pr` y devolver el estado anterior al paso.

## automations/avisar-pmo.json

- **Predicción:** cada paso a `atascado` publica un comentario en ecojet-team#10 con el paso, el estado anterior,
  la sesión y la PR, y la línea «Aviso automático de Port (piloto #28). Actúa el Ecojet PMO.».
- **Observable:** el comentario en #10, con autor el token de `GITHUB_ECOJET_TEAM_ISSUES`.
- **Reversión:** borrar o despublicar `avisar_pmo` y revocar el token. Los comentarios publicados se quedan
  (no se borra nada en GitHub sin orden).

## Prueba de uso (S6)

1. **Ronda real:** la ronda 4 de Ecojet#760 se lanza desde la acción, sobre el paso de #323 que corresponda.
   Pasa si en Port se ven la sesión de Factory, el estado `en curso` y después el estado real al terminar
   (PR, cabeza y evidencias puestas por el PMO o por el emisor). Falla si hace falta salir de Port para saber en
   qué estado está.
2. **Atasco provocado:** solo sobre un paso de prueba, `ecojet-piloto-prueba-atasco`, nunca sobre uno real. Se pone
   `estado: en curso` y `vigilancia_vence` a ahora + 2 minutos. Pasa si en menos de 5 minutos el paso queda
   `atascado` y aparece el aviso en #10. Al terminar se borra solo esa entidad de prueba.

### Cómo se repite la S6 cuando existan las automatizaciones (kimi-cuentas#36)

1. Comprobar que `marcar_atascado_por_tiempo` está **activada** solo con el sí del PMO; si sigue desactivada, el
   resultado esperado es el mismo de L5 (vence el temporizador y el estado no cambia).
2. `python3 -I ecojet-piloto/s6.py --armar 2` y anotar `desde`.
3. A los 3 minutos, `python3 -I ecojet-piloto/s6.py --observar <desde>`: pasa en Port si hay `TIMER_EXPIRED`
   después de `desde`, `estado: atascado` y `estado_previo: en curso`.
4. El aviso en ecojet-team#10 se comprueba aparte: depende de la clave de GitHub, que sigue sin autorizar.

## Riesgos abiertos

- Port marca acciones y automatizaciones como componentes antiguos y recomienda workflows. Su lanzador nativo de
  Factory (`execute_droid`) solo existe como nodo de workflow. Cuando pueda leer Port, comparo esta definición con
  un workflow equivalente y propongo uno de los dos al PMO.
- Factory no envía webhooks. La detección de inactividad tarda el intervalo de resync más 30 minutos.
- Secretos necesarios en Port, cada uno con el sí del PMO: `FACTORY_API_KEY`, `FACTORY_ECOJET_ENVIRONMENT_ID` y
  `GITHUB_ECOJET_TEAM_ISSUES` (Issues: write solo en ecojet-team).
- Lo marcado `_inferido` en cada fichero.
