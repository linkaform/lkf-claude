# Deploy y rollout a cuentas

> Cómo llevar un cambio de código a las cuentas sin tumbar ninguna. El
> despliegue lo corre Paco o quien él diga; esta guía es para planearlo bien y
> para dejarlo listo. Para Sanic ver también
> `patterns/sanic_sdk_errores_y_deploy.md`; para formas,
> `operacion/operacion_formas.md`.

## Qué necesita cada cambio

| Cambié… | Llega a la cuenta con… |
| --- | --- |
| `lkf_addons/addons/<mod>/app.py` o `model.py` | build de imagen + `./lkf update prod <id>` |
| `modules/<mod>/items/scripts/…` | `lkfaddons install -m <mod> -i scripts` por cuenta |
| `*_sdk.py` / Sanic | imagen de Sanic + instalar el `_sdk.py` por cuenta |
| front | push a master (Vercel) |

Al terminar un cambio en scripts, **lista los archivos tocados**: no llegan a
ninguna cuenta hasta instalarlos, y si no lo dices se quedan solo en local.

## Orden

1. Back antes que front, y compatible con el front actual.
2. `./lkf update prod` en **todas** las cuentas y, cuando terminó en todas,
   recién `-i scripts`. Nunca en paralelo: el script nuevo puede depender de
   código que solo trae la imagen nueva.
3. La imagen de prod copia el árbol de trabajo en el build: lo que tengas
   local, aunque sea de otro commit, se va a `latest`. Build desde un worktree
   limpio.

## Antes de instalar scripts en varias cuentas

- `git -C addons/modules fetch origin` y, por cada rama de cuenta,
  `git rev-list --left-right --count origin/<rama>...<rama>`. Si alguna está
  atrás, actualízala antes: alguien pudo pushear directo a esa rama y el
  install subiría la versión vieja a prod.
- Después de cada `workwith`, busca en la salida
  "resueltos a favor de tu rama": el merge de master se resolvió quedándose
  con la versión de la cuenta y esa cuenta se queda sin el cambio.
- Tras un pull o rebase de `addons`, `docker compose restart lkf-addons`: los
  `bin/*.py` montados como archivo quedan apuntando al archivo viejo.

## Una cuenta a la vez

Los cambios que **escriben** (permisos, shares, workflows, formas) se
despliegan una cuenta a la vez, nunca en lote, ni siquiera de cuentas chicas.
Ya hubo una caída por desplegar en masa. Ciclo por cuenta:

1. Simulación o chequeo de solo lectura.
2. Update / instalación.
3. Probar con un usuario y revisar Grafana.
4. Reportar y esperar OK para la siguiente.

El update del contenedor (`./lkf update prod`) sí se corre en todas seguidas:
`latest` es compartido y los contenedores se recrean solos.

## Cambios transversales (`base/`, todos los scripts)

Todo cambio en `lkf_addons/addons/base/` corre en el `__init__` de todos los
scripts de **todas** las cuentas, incluidas las que no son de Clave 10 (usan
la misma imagen y la toman cuando su contenedor se recicla, así que un bug
puede tardar horas en aparecer). Antes de un cambio así:

1. Config por cuenta primero (`account_settings`, flags en minúsculas; nada
   de listas de cuentas en el código).
2. Línea base con la imagen vieja: mismos scripts, respuesta y tiempo por
   cuenta.
3. Pruebas locales: positivo, negativo, robustez, overhead.
4. Una cuenta no-Clave 10 en solo lectura (instanciar `Base` sin escribir).
5. Después del update, comparar cada cuenta contra su línea base.

## Reglas que cambian datos

Antes de instalar una regla de back que altera datos al guardar (topes,
cierres automáticos) o de un ajuste masivo de registros, **cuenta en todas
las cuentas** con `clave10-mongo` cuántos registros afectaría, con su
distribución. Un tope de 10 h probado en una cuenta habría cortado ~3,000
turnos reales de 24 h en otra. Si una cuenta se sale del patrón, avisa antes.

En cambios masivos di qué escribe en registros de forma (dispara workflows y
puede saturar) y qué no; prefiere la ruta sin workflow (catálogo) y nada de
`$set` directo en Mongo sin acordarlo.

## Las cuentas

- `./lkf workwith --list` lista los dominios del `accounts.ini`.
- Todas las cuentas deben tener lo mismo que master salvo personalizaciones
  reales: aplica master y solo avisa lo que se pierda. Detecta
  personalizaciones antes (override en la rama de la cuenta, campos de más en
  la forma; ver `operacion_formas.md`).
- La lista de cuentas Clave 10 con IDs y ramas no va en este repo (es
  público): pídesela al equipo.
