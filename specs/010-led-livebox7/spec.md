# Spec 010 — Control de los LED en el Livebox 7

| Campo   | Valor |
|---------|-------|
| Estado  | Implementada |
| Fecha   | 2026-12-27 |
| Equipo  | Livebox 7 (`ARLTFIBRA7`, FW `05.03.01.019C build5`) |
| Depende | Specs 003, 004 (formato de horario), 006 (protocolo) y 009 |

## 1. Hallazgo

La spec 006 descartó el control de los LED en el Livebox 6: el router guarda el horario, pero
las luces no se apagan. En el Livebox 7 la misma página **sí actúa sobre las luces**:

| Aspecto | Livebox 6 | Livebox 7 |
|---------|-----------|-----------|
| `led_scheduling.htm` y `cgi_led_schedule.js` | Existen | Existen, con los mismos campos |
| Acceso desde la web | Página sin enlazar | Enlazada desde *Estado de los LED* (`support_leds.htm`), que muestra si la programación está activada |
| Efecto de apagar (`000000` × 7) | Ninguno | **Se apagan todas las luces**, confirmado por el usuario |

`cgi_led_osp.js` no sirve para saber si las luces están encendidas: con todas apagadas sigue
devolviendo `green`/`on`. Informa del estado de cada servicio, no de la luz.

## 2. Protocolo

El de la spec 006, §1. Orden: `ui_led_scheduler` desde `led_scheduling.htm`, sin
`action_params`; la web espera 5 s.

| Cfg | Valor |
|-----|-------|
| `led_sch_enable` | `0` = «Activar los LED permanentemente: Sí»; `1` = se aplica el horario |
| `led_sch0` … `led_sch6` | Lunes … domingo, 24 bits en hex (bit alto = 00:00); `1` = encendidos esa hora |

El equipo de prueba tenía `led_sch_enable=1` con `FFFFFF` los siete días: horario activado y
siempre encendidos.

## 3. Historias de usuario

### US23 — Apagar y encender las luces del router (P1)
**Aceptación**
1. `switch` *LED* (categoría configuración). `on` = encendidas, siempre o con horario; `off` =
   apagadas siempre.
2. Apagar guarda los siete días a `000000`. Encender es «Activar permanentemente: Sí»: quita
   el horario, igual que el switch *Acceso a Internet*.
3. Atributos: `mode` (`on` / `off` / `scheduled`) y `schedule` si hay horario.

### US24 — Programar las horas (P2)
**Aceptación**
1. Acción `orange_livebox_es.set_led_schedule` sobre el switch *LED*, con las horas en las que
   las luces están **encendidas** cada día. Mismo formato que `set_access_schedule`: `8-23`,
   `-` = apagadas todo el día, día omitido = encendidas todo el día, sin días = encendidas
   permanentemente.
2. Usarla sobre otro switch da un error claro y no envía nada.

### US25 — El Livebox 6 no cambia (P1)
**Aceptación**
1. En el Livebox 6 no aparece el switch *LED*.
2. El Livebox 6 recibe exactamente las mismas peticiones y órdenes que antes.

## 4. Requisitos

| ID      | Requisito |
|---------|-----------|
| FR-1001 | `led_schedule` se lee en cada ciclo solo en los modelos de `MODEL_ONLY_CGIS` (`ARLTFIBRA7`). |
| FR-1002 | `RouterData.leds: LedStatus \| None` (`schedule_enabled`, `schedule`, `mode`). `None` = sin control de LED y sin switch. |
| FR-1003 | `Feature.LED_CONTROL` y `async_set_led_schedule(schedule \| None)`; `None` = encendidas permanentemente. Con reintento por router ocupado y 5 s de asentamiento (spec 003). |
| FR-1004 | Solo se envían los campos que cambian (constitución II). |

## 5. Decisiones

- **Por modelo, no por página.** Es una excepción al criterio de la spec 009: el Livebox 6
  también declara la página y el CGI, así que su presencia no demuestra que funcionen. Un
  modelo nuevo se añade solo tras comprobar las luces a la vista (constitución II).
- **Sin atributo de indicadores.** La spec 006 preveía mostrar `led_osp`, pero no refleja las
  luces y repetiría lo que ya dicen los sensores de Internet, WiFi y teléfono.

## 6. Validación en vivo

| Prueba (2026-12-27) | Resultado |
|--------|-----------|
| Apagar (`000000` × 7), con las luces a la vista | **Se apagan todas**, confirmado por el usuario |
| `led_osp` con las luces apagadas | Sin cambios: sigue en `green`/`on` |
| Horario 8-23, apagar y encender con el driver | Guardados por el router; el modo leído después es el esperado en los tres casos |
| Internet y WiFi durante las pruebas | Sin cortes |
| Encender con `led_sch_enable=0` tras apagar, con las luces a la vista | **Se encienden**, confirmado por el usuario, aunque el horario guardado siga a `000000` |
| Apagado y encendido automáticos por horario, a la vista | Pendiente |
