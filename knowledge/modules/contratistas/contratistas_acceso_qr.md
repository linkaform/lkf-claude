# Acceso en caseta del empleado de contratista (QR)

> Índice en `contratistas.md`. Código en `lkf-sanic-apps/addons/accesos/contratistas_acceso.py`.

## QR
- `get_qr_empleado` genera `EMP:<_id del empleado>`. El `_id` es el mismo en la
  cuenta del contratista y en la del cliente (sync).
- El prefijo deja al front decidir sin preguntar a dos backends: con `EMP:` va a
  `empleados_sdk.py` → `buscar_qr_caseta`; lo demás es un pase (`script_turnos.py`).
  En el input de Accesos, `page.tsx` solo deja pasar hexadecimal o `EMP:`.
- El back acepta el QR con o sin prefijo (`id_de_qr`). En `BITACORA_ACCESOS` el
  `codigo_qr` es el id **sin** prefijo, para que `do_out` empate la salida.

## Qué revisa `empleado_puede_entrar` (junta todos los motivos)
1. Empleado propio (sin empresa o empresa = `ctr_empresa_propia`) → no aplica.
   Sin empresa propia dada de alta → 409 (falla cerrado).
2. Activo, no vetado, sin suspensión con días sin acceso (`suspension_empleado`).
3. Contrato con esta cuenta como `cliente_id`, no Cancelado ni Pendiente, con
   `inicio <= hoy <= fin`. Solo pausados → "Contrato pausado".
4. Requerimientos de Persona **limitantes** del empleado: `estado_manual` gana; si
   no, `_cum_estado` calculado en el momento (el guardado no se recalcula cuando
   un documento vence). Lo no limitante nunca bloquea.

## Rutas
`/empleados/buscar_qr_caseta`, `/empleados/acceso_empleado` (re-evalúa; 403 con
motivos, 409 si ya está dentro, 500 si la bitácora rechaza), `/empleados/salida_empleado`.

## Pendiente
- Salida ofrecida aunque haya entrado por otra caseta (no filtra ubicación).
- No valida que la caseta esté entre las ubicaciones del contrato (ids no cuadran entre cuentas).
- No registra intentos denegados. Rostro (lkf-face) fuera.
