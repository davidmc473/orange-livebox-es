# Spec 009 — Compatibilidad con el Livebox 7

| Campo   | Valor |
|---------|-------|
| Estado  | Implementada y validada en vivo (lectura y todas las órdenes) |
| Fecha   | 2026-12-22 |
| Equipo  | Livebox 7 (`ARLTFIBRA7`, HW `ARLTLBFIB71.0.0`, FW `05.03.01.019C build5`) |
| Depende | Specs 001–005, 008 |

## 1. Hallazgo

El Livebox 7 usa la misma web Arcadyan que el Livebox 6: mismo cifrado de formularios, mismos
CGI y mismas órdenes. Por eso se amplía el driver `arcadyan` en lugar de crear otro
(constitución IV). Diferencias encontradas al comparar sus páginas y CGI:

| Aspecto | Livebox 6 | Livebox 7 |
|---------|-----------|-----------|
| Campos de login | `do_encode(btoa(rand32 + " " + md5hex(btoa(v))))` | `do_encode(btoa(ArcMD5(sal + btoa(v))))`, con una sal por campo en cada `login.htm` |
| `cgi_firewall_main` | Existe | No existe |
| CGI o página inexistente | 404 | Corta la conexión |
| Puertos | LAN1–LAN4 | LAN1–LAN3 y `2.5G LAN` (puerto 4) |
| Renombrar: `action_params` | `"<MAC>,<nombre>"` (con comillas) | `<MAC>/<nombre>` (sin comillas) |
| Renombrar: caracteres | Todos menos `' " \ / & \` $` | Solo `[_A-Za-z0-9\- ]` |
| Control parental | — | Campo adicional `macFilter_sch_enable_<n>` |
| Ids numéricos de `addCfg` | — | Muchos cambian (p. ej. `rm_en`, `client_mac<n>`) |
| MAC (OUI) | `60:8D:26` | `70:3E:76` |

`ArcMD5(x)`, pese al nombre, es `sha512hex(md5hex(x))`. La página conserva también la
asignación del esquema antiguo, pero la sobrescribe con la de la sal.

Los ids numéricos no exigen cambios: el driver ya los lee de cada CGI antes de escribir.

La web de este equipo declara campos de 6 GHz (`wl_enable6G`, `curr_channel_6g`), pero vacíos:
solo tiene 2,4 y 5 GHz.

## 2. Historias de usuario

### US21 — Usar la integración con un Livebox 7 (P1)
**Aceptación**
1. El alta (manual o por descubrimiento) reconoce «Livebox 7» y acepta la contraseña.
2. Las entidades son las mismas que en el Livebox 6, con los puertos LAN1–LAN3 y 2.5G LAN.
3. El Livebox 6 sigue funcionando igual.

### US22 — No dejar el router en un estado inseguro que la web impide (P1)
**Aceptación**
1. Si la red de invitados exige contraseña y no tiene, activarla desde HA da un error claro y
   no envía nada. La web tampoco lo permite.
2. Lo mismo con el acceso remoto si no tiene usuario o contraseña: activarlo expondría la
   administración del router a Internet.

## 3. Requisitos

| ID     | Requisito |
|--------|-----------|
| FR-901 | El esquema de login se elige por la página: si `login.htm` incrusta una sal para el campo, se usa; si no, el esquema del Livebox 6. |
| FR-902 | `ARLTFIBRA7` → «Livebox 7», con los puertos 1–4 y el nombre que declara el router. |
| FR-903 | Descubrimiento también por el OUI `703E76`. |
| FR-904 | En el Livebox 7 no se pide `firewall_main`; el cortafuegos se lee de `infoInternet`, que declara `firewall_level` y `firewall_enable` con los mismos ids. El Livebox 6 sigue usando `firewall_main`. |
| FR-905 | El formato y los caracteres al renombrar se eligen por lo que declara `network_customize.htm`. |
| FR-906 | `macFilter_sch_enable_<n>` se actualiza en las reglas existentes: `1` con horario, `0` al bloquear o permitir. |
| FR-907 | Si `wifi_guest.htm` comprueba que haya contraseña, activar la red de invitados se rechaza cuando `security_type24G3` no es `open` ni `owe` y `sharedkey24G3` está vacío. |
| FR-909 | Si `advanced_user_remote_access.htm` comprueba el usuario, activar el acceso remoto se rechaza cuando `remote_user` o `remote_pwd` están vacíos. |
| FR-908 | El Livebox 6 recibe exactamente las mismas peticiones y órdenes que antes de esta spec. |

## 4. Decisiones

- **Detectar por capacidades, no por modelo**, salvo los CGI que faltan, que no se pueden
  averiguar sin provocar el corte. Un cambio de firmware puede llevar estas
  diferencias a otro equipo; la página dice siempre qué espera.
- **`macFilter_sch_enable` no se envía en reglas nuevas.** La web escribe en el índice de la
  regla anterior, que en una regla nueva no existe, así que el campo no viaja. Se replica tal
  cual (constitución II). En vivo, un horario en una regla nueva se aplica aunque el campo valga `0`.

## 5. Fuera de alcance

- Banda de 6 GHz, MLO y demás funciones propias de WiFi 7.
- Reinicio automático programado (`auto_reboot`).

## 6. Validación en vivo (2026-12-22)

| Prueba | Resultado |
|--------|-----------|
| Login con sal | Aceptado al primer intento |
| Ciclo de lectura completo | Correcto en unos 2 s, con todos los datos |
| Clientes, tipo de conexión, señal y velocidad | Correctos: 14 conocidos, 10 conectados |
| Hacer sonar el teléfono, enviado una vez con el driver | Aceptado (HTTP 200) y **el teléfono ha sonado**, confirmado por el usuario |
| Control parental sobre un dispositivo desconectado: bloquear, horario y permitir | Guardado por el router en los tres casos, incluido `macFilter_sch_enable_0`; al permitir se elimina la regla |
| Control parental sobre un equipo conectado (un router doméstico por cable) | Con horario y con bloqueo total, 0 de 3 conexiones a Internet; al permitir, 3 de 3. La web del router sigue accesible durante el bloqueo |
| Renombrar, con el mismo nombre que ya tenía | Guardado por el router (`<MAC>/<nombre>`) |
| Activar invitados sin contraseña y acceso remoto sin credenciales | Rechazado sin enviar nada |
| WiFi principal: apagar y encender | Se apagan las dos bandas y vuelven; los 6 clientes WiFi se reconectan en unos 45 s |
| Invitados (con contraseña): activar y desactivar | Correcto, sin alterar ningún otro campo |
| Acceso remoto (con credenciales): desactivar y activar | Correcto, sin alterar ningún otro campo |
| Reinicio | Router de vuelta en unos 80 s; WAN y teléfono, en unos 2 min |

La orden de renombrar crea una ficha para el dispositivo que ni la web ni la integración
permiten borrar después.
