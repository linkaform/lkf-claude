---
name: clave10-buscar-fotos-backblaze
description: Localiza fotos/archivos de Clave10/Linkaform guardados en Backblaze B2 (URLs f001.backblazeb2.com/file/app-linkaform/...). Úsala cuando alguien pase una URL de backblaze y pregunte a qué registro/folio/cuenta pertenece, cuando un cliente reclame una foto "que sí subieron" pero no aparece en el registro (evidencia de devolución, entrega, INE, etc.), cuando pidan "busca esta foto", "ubica estas fotos", "recupera la foto", o cualquier cosa de buscar/listar archivos en backblaze o el bucket. Cubre: decodificar la URL, buscar qué registro de Mongo la referencia en una cuenta, y listar el bucket por ventana de tiempo para encontrar fotos subidas pero nunca ligadas (huérfanas).
---

# Buscar fotos de Clave10 en Backblaze

## Cómo leer la URL

```
https://f001.backblazeb2.com/file/app-linkaform/public-client-126/116852/660459dde2b2d414bce9cf8f/6aa6c0bb80ea51fd0ba021db.jpg
                                  bucket        cuenta dueña     form   field_id                 ObjectId = nombre
```

- **`public-client-126/116852/660459dd...` NO dice de qué cliente es la foto.** Web
  (`clave10/src/lib/get-upload-image.tsx`) y app (`clave10-app/utils/utils.ts` →
  `createFileFormData`) suben TODO con form 116852 / field 660459dd... fijos, y esa forma
  es de la cuenta 126. Todas las fotos de todos los clientes caen en esa misma carpeta.
  Es por diseño; no es la causa de que una foto "falte".
- **El nombre es un ObjectId**: los primeros 8 hex son el timestamp UTC de subida.
  `python3 -c "import datetime;print(datetime.datetime.fromtimestamp(0x6aa6c0bb, datetime.timezone.utc))"`
- Cada `.jpg` tiene un `.thumbnail` hermano.
- El registro real vive en la Mongo del cliente (`infosync_answers_client_<account_id>`,
  colección `form_answer`) y guarda `{file_name, file_url}` dentro de `answers`.

## Paso 1 — ¿Qué registro la referencia?

Pide la cuenta si no la sabes (el dominio de `addons/secrets/accounts.ini` y su `account_id`).
Nunca imprimas secciones del ini sin tapar **todas** las llaves (`apikey`, `*_password`,
`openrouter_api_key`, tokens): usa `cut -d= -f1` o filtra solo `account_id`.

```bash
S=<carpeta de esta skill>/scripts
docker cp $S/find_file_in_account.py lkf-addons:/tmp/find_file_in_account.py
docker exec -w /srv/scripts/addons/config lkf-addons \
  python3 /tmp/find_file_in_account.py <dominio> <account_id> <ObjectId> [all] 2>&1 \
  | grep -v -i "apikey\|jwt\|password\|openrouter"
```

- No usa `workwith`: la cuenta activa (`secrets/current_domain`) no cambia.
- Sin `all` busca en una ventana de -6h a +48h de la subida; si no hay match, repetir con `all`.
- Imprime el `_id`, form, folio y todos los `file_url` del registro → normalmente la "otra
  foto" que piden está en el mismo registro.
- Para saber qué es cada field_id: `grep -rn <field_id> addons/lkf_addons/addons/*/model.py`.
- En el contenedor `/tmp` no se puede borrar (Operation not permitted); es inofensivo.

## Paso 2 — Foto que "sí subieron" pero no está en el registro

Si el campo está en `null` en el registro, la foto pudo subirse al bucket y nunca
mandarse en el payload de guardado (huérfana). Lista el bucket en la ventana entre la
foto anterior del mismo flujo y el `updated_at` del registro:

```bash
scripts/b2_list_window.sh "2026-09-13 15:36" "2026-09-13 15:45"
```

- Usa la CLI `b2` ya autorizada (`~/.b2_account_info`). Solo lectura. Si no tienes llaves
  de B2, este paso no se puede: pídeselo a Paco.
- Lista por prefijo de 6 hex (bloques de ~256 s), así que puede traer archivos un poco
  fuera de la ventana; ordena por hora.
- Por cada candidata, confirma que **no** esté referenciada (Paso 1 con `all` y ese
  ObjectId). Si nadie la referencia y cuadra en tiempo, es la huérfana.
- La carpeta es compartida por todos los clientes: pedir al usuario que confirme por el
  contenido (abrir la URL pública) antes de darla por buena.
- Con varias candidatas, que el usuario elija **copiando la URL/ObjectId exacto**, y repetírselo
  antes de escribir: en el folio 14276 se ligó primero `6ab063f0…` (portón en Veracruz,
  otro cliente) cuando era `6ab063f4…`, 4 s después. La marca de agua de ubicación
  (Timemark) de la foto vs la ubicación del registro ayuda a descartar.
- `file_name` al ligar: `evidencia_<ms>.jpg` con los ms de subida de B2 (`_u0<ms>` en el
  file id del `b2 ls --long`).

## Método preferido para fotos de evidencia de un script: los LOGS de LinkaForm

Antes de buscar por horario en B2, revisa si la foto pasó por un script (p. ej.
`articulos_consecionados.py`, `update_article`). `script_log` en la Mongo de la cuenta no
trae el payload, pero su `traceback` es una URL pública a un `.log` en
`public-client-<cuenta>/scripts/logs/` que incluye la línea
`python <script>.py '<jwt>' '<json>'` con `record_id` y la evidencia exacta que mandó la app.
**El log trae el JWT: nunca imprimir la línea completa.**

En gfh (2026-09-25) así se recuperaron 5,703 fotos con scripts hechos para ese caso
(no viven aquí: eran de una sola vez). El método: juntar los renglones sin evidencia,
bajar los logs del script cercanos al guardado, emparejar por `record_id` (o
`id_movimiento` en devoluciones parciales) y escribir con guarda sobre el arreglo
completo leído (NO usar `$in:[None]` sobre `grupo.0.campo`, siempre se cumple).
- Listado rápido de B2 por prefijo: `b2_list_prefix_fast.py <hex...>` (b2sdk, ~1s por 18h).
- Regla para devoluciones totales multi-equipo: foto de una llave → solo su renglón;
  foto de varias llaves → todos los renglones; número que no coincide por error de captura → no se toca.

## Después

- Ligar la foto al registro es escritura en producción: confirmar con el usuario, y ojo que
  `patch_forms_answers` reemplaza todo el `answers` (mergear sobre el registro completo).
- Si la causa es de la app (foto subida pero no enviada al guardar), avisar para revisar
  el flujo; no arreglar sin que lo pidan.

## Caso real de referencia

gfh (29954), Concesión de Activos form 147059, folio `13349-29954`: la evidencia de
devolución estaba en `null`; el listado de B2 encontró `6aa6c423acdceb8f53b8af79.jpg`
(15:41:23 UTC, entre la INE de devolución 15:40:21 y el guardado 15:42:07), huérfana.
Se confirmó que era la llave.
