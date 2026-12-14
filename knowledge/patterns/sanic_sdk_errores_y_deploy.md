# Scripts `*_sdk.py`: errores, deploy y trampas de Sanic

> Complementa `legacy_script_migration.md` (cómo migrar) y
> `sanic_app_service_routes.md` (dónde vive la lógica). Aquí: que los errores
> lleguen como error, cómo llevar un cambio de Sanic a prod y qué confunde en
> local.

## Un 400 de Sanic llega al front como éxito

`dispatch()` (`app/middleware/auth.py`) regresa la respuesta tal cual; no
falla con status ≥ 400. Si el `_sdk.py` solo hace
`sys.stdout.write(simplejson.dumps(response.json()))`, un 400 de Sanic llega
al front como HTTP 200 / `success: true` y el front muestra "guardado" sin
haber guardado nada.

Patrón correcto (dos variantes, ya en uso):

```python
# Variante 1 (activos_sdk.py): relanzar
def raise_for_error(response):
    if response.status_code < 400:
        return
    body = response.json() if response.content else {}
    exception = body.get('exception') if isinstance(body.get('exception'), dict) else body
    exception.setdefault('status_code', response.status_code)
    raise Exception(simplejson.dumps({'exception': exception}))

# Variante 2 (articulos_consecionados_sdk.py): stderr + exit 1
if response.status_code >= 400:
    sys.stderr.write('Exception: ' + simplejson.dumps({'exception': body}))
    sys.exit(1)
sys.stdout.write(simplejson.dumps(body))
```

Con eso el mini-back y prod responden `success: false` / `error.exception`,
igual que un `LKFException` de addons. **Revísalo en cada `_sdk.py` nuevo o
que toques**: al 2026-12-14, 42 de los 61 `_sdk.py` de master de
sdk-modules-sanic no lo hacen.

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
