# Gotchas de la API de LinkaForm

> Comportamientos de LinkaForm que no se ven en el código y que ya causaron
> bugs o diagnósticos equivocados.

## Patch desde otro usuario reasigna el dueño

`patch_multi_record` hecho con la API key de la cuenta sobre el registro de un
usuario deja el registro con `user_id` = el dueño de la cuenta. Si el mismo
usuario edita su registro (con su JWT), el `user_id` se conserva.

- Asistencia y Check In buscan "lo abierto" por `user_id` del registro: si
  otro lo edita, el registro "desaparece" para su dueño.
- En pruebas no edites registros de un usuario con la API key: usa registros
  del dueño de la cuenta o el JWT del propio usuario.
- Cualquier flujo donde un supervisor, admin o cron edite el registro de un
  guardia le quita la propiedad.

## `patch_forms_answers` reemplaza `answers` completo

Ver `patch_record.md`: no mergea campo por campo. Lee el registro, mergea y
manda el `answers` completo.

## Borrar un registro vacía `answers`

Al borrar desde LinkaForm, el doc en `form_answer` queda con `deleted_at` y
`answers: {}`. Si estaba en `version: 1`, tampoco hay nada en `answer_version`.
Restaurarlo desde "Borrados" da un registro vacío.

- Si el registro vino de la app, el original sigue en el CouchDB del usuario
  (`clave_{user_id}`, status `received`) con el `record` completo. Para
  recuperarlo: clonarlo a un doc **con `_id` nuevo** y `status: synced`, y
  disparar el sync. No reusar el `_id` viejo: sigue ocupado en Mongo.
- Para clientes: borrar en LinkaForm es definitivo en la práctica. Confirmar
  que es de prueba antes.

## Compartir es lento y tarda en verse

Compartir una forma, catálogo o script tarda más mientras más usuarios lo
tienen compartido, y después de un share que respondió bien el permiso puede
tardar **minutos** en verse en `get_user_forms/catalogs/scripts`.

- No diseñes verificaciones inmediatas después de un share ni reintentos
  automáticos: solo un status distinto de 2xx es falla.
- Releer justo después y recompartir lo "faltante" genera llamadas repetidas
  y carga (fue parte de la caída de prod del 2026-11-02).

## `get_user_scripts` sin `flat` no ve scripts en carpetas

`lkf_api.get_user_scripts(uid)` solo regresa el primer nivel. Los scripts
`*_sdk.py` viven en carpetas: usa `get_user_scripts(uid, flat=True)`.
`set_item_permits` y el diagnóstico de menús ya lo usan
(`lkf_addons/addons/base/app.py`).

- Usuario inactivo (`is_active: False`): `user_admin/{id}/scripts|catalogs`
  regresa `{'meta': ..., 'objects': []}` aunque el ítem sí tenga el share.
  Para ver permisos reales, lee del lado del ítem (`item/{id}/get_users`).

## Unshare no quita el acceso offline

Quitar un catálogo en LinkaForm no saca al usuario del `_security` de
`catalog_records_<id>` en CouchDB (se vio que seguía ahí 10+ min después). La
app baja los catálogos con el usuario de CouchDB, así que el acceso offline
depende de `_security`, no del share.

- Para saber si la app necesita un catálogo, prueba con un usuario que
  **nunca** lo haya tenido.
- Para ver el acceso real, lee `_security` del db desde `lkf-addons`
  (`lkf_api.couch.cdb['catalog_records_<id>'].resource.get_json('_security')`).

## Scripts públicos (llamados sin sesión)

`lkfaddons install` no marca un script como público. Sin eso el runner
responde 400 "El usuario es anónimo y el script es privado" (404 code 11 si
no está instalado). Se marca por cuenta con:

```
PATCH https://app.linkaform.com/api/infosync/scripts/<script_id>/
Authorization: jwt <JWT del dueño>
{"properties": {"container": "<imagen>", "is_public": true}}
```

Manda también `container` (`linkaform/sanic-app:latest` para `*_sdk.py`,
`linkaform/addons:latest` para addons) para no perderlo. El `script_id` sale
de `LKFModules` (`clave10-mongo`: `find '{"item_name": "<nombre>"}' --coll LKFModules`).

**Ojo con secretos:** la respuesta de `POST /api/infosync/scripts/run/` trae
en `log` la línea de comando con el payload completo, y queda en el log del
script. No mandes credenciales en el payload.

## Errores que en prod son stderr

El runner de LinkaForm en prod trata **cualquier** salida a stderr como error,
aunque el script termine bien. El mini-back local solo marca error con
returncode ≠ 0 o `Exception:` en stderr, así que no lo reproduce. Un
`SyntaxWarning` de Python 3.12 al importar un módulo basta para tumbar un
script en prod (ver `anti_patterns.md` #13).
