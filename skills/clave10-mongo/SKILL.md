---
name: clave10-mongo
description: Consulta en solo lectura la Mongo de cualquier cuenta de Clave 10 (form_answer y demás colecciones) sin cambiar la cuenta activa ni escribir scripts temporales. Úsala siempre que haya que ver datos reales para diagnosticar — "revisa el registro X", "qué tiene la configuración de la cuenta Y", "cuántos pases hay…", "por qué no carga…", confirmar una causa antes de proponer un fix, o comparar un dato entre cuentas. Nunca escribe; para escribir hay que hacerlo aparte y con confirmación.
---

# clave10-mongo

`scripts/mro` corre consultas de solo lectura contra la Mongo de una cuenta,
dentro del contenedor `lkf-addons`. No cambia `current_domain` (no usa
`workwith`), no copia nada al contenedor ni deja archivos en los repos.

## Requisitos

- Stack arriba: contenedor `lkf-addons` corriendo.
- La cuenta en `addons/secrets/accounts.ini` (sección con el dominio).
- `addons/config/local_settings.py` actual, el que lee `accounts.ini`. Si
  `mro` dice que no lo lee, pide la versión actual al equipo.
- Usa el `current_env` del ini (prod o preprod): revisa la línea `cuenta:`
  que imprime antes de sacar conclusiones.

## Uso

Desde la carpeta de esta skill:

```bash
sh scripts/mro <dominio> find '<filtro>' [--limit N] [--fields a,b] [--sort campo:-1]
sh scripts/mro <dominio> count '<filtro>'
sh scripts/mro <dominio> distinct <campo> ['<filtro>']
sh scripts/mro <dominio> aggregate '<pipeline>'
sh scripts/mro <dominio> collections
```

- `--coll` cambia la colección (default `form_answer`).
- stdout trae solo el JSON; los avisos y logs van a stderr.
- Filtros en JSON extendido de Mongo: `{"_id": {"$oid": "..."}}`,
  `{"updated_at": {"$gte": {"$date": "2026-12-01T00:00:00Z"}}}`.
- Siempre agrega `"deleted_at": {"$exists": false}` salvo que busques borrados.

## Barreras

- Rechaza `$out`, `$merge`, `$function`, `$where` y `$accumulator`.
- `maxTimeMS` de 30 s y lectura en secundario.
- Verifica que el `ACCOUNT_ID` del API coincida con el del ini antes de leer.

## Trampas

- **El límite de 20 también corta `aggregate`** (tope 500 con `--limit`). El
  aviso `(N resultados, mostrando 20)` sale por stderr: si solo lees stdout,
  los conteos salen truncados sin avisar. Para contar, agrupa en Mongo
  (`$group`/`$count`) o pagina con `$skip` + `$limit` en el pipeline.
- **Rutas `grupo.0.campo` sobre arreglos:** en proyección no indexan (sale
  vacío) y en filtros `{$in: [None]}` siempre se cumple. Usa `$arrayElemAt`
  o `$unwind`.
- **Compara IDs imprimiéndolos**, nunca a ojo: muchos field_id y obj_id de
  catálogo se parecen.
- Para saber qué es un field_id:
  `grep -rn <field_id> addons/lkf_addons/addons/*/model.py modules/`.

## Colecciones útiles

- `form_answer`: registros (`form_id`, `folio`, `answers`, `deleted_at`).
- `answer_version`: versiones previas; se ligan por `connection_record_id`
  (= `_id` del registro). Un `$lookup` desde `form_answer` truena por tiempo:
  primero `distinct connection_record_id` y luego `find` por `_id $in` en
  lotes de ~400.
- `script_log`: corridas de scripts (`script_id`, `status`, `traceback`). Un
  script sin permiso queda `running` con `Sin permisos usuario: …`.

## Si hace falta escribir

`mro` no escribe. Una corrección de datos se hace aparte, con un script
revisado, primero en modo dry-run, y con confirmación explícita del usuario
antes de tocar producción.
