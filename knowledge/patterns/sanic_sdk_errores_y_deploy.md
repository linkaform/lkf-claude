# Scripts `*_sdk.py`: errores, deploy y trampas de Sanic

> Complementa `legacy_script_migration.md` (cómo migrar) y
> `sanic_app_service_routes.md` (dónde vive la lógica). Aquí: que los errores
> lleguen como error, cómo llevar un cambio de Sanic a prod y qué confunde en
> local.

## Un error de Sanic termina el script con error

Desde el 2026-12-14 (lkf-sanic-apps#72, en prod en las 15 cuentas),
`dispatch()` (`app/middleware/auth.py`) llama a `raise_for_error()` cuando la
ruta responde `>= 400`. Lanza `Exception('{"exception": {title, msg,
status_code}}')`, el traceback cae en stderr y el runner (prod y mini-back)
responde HTTP 400 con `success: false` / `error.exception`, igual que un
`LKFException` de addons. El traceback de Sanic va a stdout (`_print_trace`) y
llega al `log`, no al front.

Por eso un `_sdk.py` solo necesita:

```python
response = handler(params)          # dispatch(...) ya lanzó si hubo error
sys.stdout.write(simplejson.dumps(response.json()))
```

- **No copies `raise_for_error` ni el `sys.stderr.write('Exception: ...')`** en
  el script: ya vive en `middleware.auth`. Las copias que quedan en algunos
  `_sdk.py` de master son anteriores al cambio y ya no se ejecutan en el
  camino de error.
- `dispatch(..., raise_errors=False)` regresa la respuesta cruda. Úsalo solo
  si el script decide algo con el status, y entonces revísalo tú.
- Las rutas de Sanic no regresan 4xx "de negocio": todo 4xx/5xx sale de
  `middleware/error_handlers.py`, así que `>= 400` siempre es fallo.
- **Lo que esto no cubre:** si la ruta responde 200 con el rechazo de
  LinkaForm adentro (p. ej. `{status_code: 400, json: {...}}` de
  `patch_multi_record`), llega como `success: true`. Eso se arregla en el
  servicio, lanzando `LKFException`.
- **Hooks y workflows:** un `_sdk.py` que corre como hook "before" de
  LinkaForm ahora falla con el error de Sanic y bloquea el guardado del
  registro.

**Front:** `apiPost` (`clave10/src/lib/api.ts`) muestra
`error.exception.msg`; `errorMsj` (`src/lib/utils.ts`) también lo entiende. Un
hook que lea `response.response.data.*` debe revisar `!success` antes: con el
fallo, `response` llega vacío.

## Llevar un cambio de Sanic a prod

Orden: repo → imagen → scripts por cuenta → front.

1. Push a `lkf-sanic-apps` master y a `sdk-modules-sanic` master
   (submódulo `app/modules`).
2. **Build desde un worktree limpio**: el stage prod hace `COPY ./`, así que
   cualquier WIP sin commit del checkout (o `app/modules` en una rama de
   cuenta) se hornea en la imagen.
   ```bash
   git worktree add --detach .worktrees/sanic-build origin/master
   cd .worktrees/sanic-build && git submodule update --init
   # copiar app/config/local_settings.py (la imagen lo importa)
   cd docker && DOCKER_DEFAULT_PLATFORM=linux/amd64 docker compose -f docker-prod.yml build
   ```
   **Sin `linux/amd64` sale arm64** y prod falla con
   "no matching manifest for linux/amd64". Verifica con
   `docker buildx imagetools inspect linkaform/sanic-app:latest`.
3. `./lkf update prod <id>` desde `lkf-sanic-apps` ("No such container" es
   normal). No imprime digest: confirma con una llamada real.
4. **Instalar los scripts en cada cuenta** (skill `clave10-account-scripts-sync`).
   La imagen nueva no basta si el `_sdk.py` gana una opción: el runner corre el
   `.py` registrado en la cuenta, y el viejo responde
   `Option 'X' not supported` (el front lo traga como lista vacía).
   Antes: `git fetch` y revisar que ninguna rama de cuenta de
   `sdk-modules-sanic` esté atrás de su origin.
5. Push del front.

Después de un `update prod`, la primera petición a cada host tarda ~15 s
(arranque en frío del contenedor); en caliente el overhead runner + Sanic es
~2–3 s.

## Trampas en local

- **Sanic guarda la cuenta al arrancar**: `routes.py` crea el servicio global
  una vez. `./lkf workwith` ya reinicia `lkf-sanic-app`; si cambiaste
  `current_domain` a mano o el contenedor se levantó con otra cuenta,
  `docker restart lkf-sanic-app` (el log dice `Cuenta activa: <dominio>`).
  Síntoma: el front ve 0 registros o datos de la cuenta anterior.
- `lkf-sanic-apps` tiene su **propio** `secrets/current_domain`.
- `/srv/lkf-sanic-app/addons/` dentro del contenedor es una copia vieja
  horneada en la imagen; el código vivo es `site-packages/lkf_addons` (montado
  de `lkf-sanic-apps/addons`). No hagas grep ahí.
- Sanic es un solo worker y las rutas llaman al servicio de forma síncrona:
  mientras una petición espera a LinkaForm, no atiende otra.
- `linkaform_api` crea un `MongoClient` nuevo en cada conexión; en un proceso
  largo como Sanic se acumulan hilos. `app/main.py` lo parcha con un cache por
  URI y pone timeout por default a `requests` (`LKF_HTTP_CONNECT_TIMEOUT`,
  `LKF_HTTP_READ_TIMEOUT`). No lo quites.
- La app móvil puede seguir llamando al script de addons: no borres el script
  viejo al migrar la web.
