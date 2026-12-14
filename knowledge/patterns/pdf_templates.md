# Plantillas PDF de LinkaForm

> Cómo se generan y guardan los PDF de un registro, y trampas al probar o
> escribir plantillas.

## El PDF queda guardado por registro + plantilla

El PDF generado se guarda en Backblaze
(`public-client-<id>/downloads/pdfs/<form>/<folio>/<template>/version_N/…pdf`).
Pedirlo otra vez (`get_pdf_record`, descargar en la app) regresa el guardado.
Para que salga con la plantilla nueva hay que actualizar el registro o borrar
el PDF ya generado.

- **Prueba plantillas con un registro de prueba sin PDF previo, nunca con uno
  de cliente**: generarlo deja el archivo guardado para el cliente.
- Borrar el PDF guardado: `POST form_answer/pdf/` (en linkaform_api,
  `api_url.record['get_record_pdf']`) con
  `{"answer_uri": "/api/infosync/form_answer/<_id>/", "filter_id": null, "archived": null, "delete": true}`
  y `jwt_settings_key='JWT_KEY'` de la cuenta. Responde
  `200 {"deleted": true, ...}`.

## Catálogos por nombre: `lkm_catalog_id`

```django
{% lkm_catalog_id 'usuarios' answers as usuarios %}
{{ usuarios.638a9a7767c332f5d459fc81 }}
```

Resuelve el catálogo por **nombre**, así la plantilla no depende del obj_id
que cambia en cada cuenta. El nombre va entre comillas simples; el segundo
argumento puede ser `answers` o un item de un grupo repetitivo. Los field_id
de los subcampos sí son estables. Ejemplo real:
`lkf_addons/addons/accesos/pdf_templates/pase_de_entrada_body.xml`.

## "Realizado por": no uses `meta.created_by_name`

- `meta.created_by_name` es quien creó el registro. Si lo crea un script o
  una programación (bitácoras de rondines), siempre es la cuenta padre.
- `updated_by_name` es el último que editó, no quien hizo el trabajo.
- Toma la persona de un campo del registro (p. ej. el catálogo `usuarios`).

## Diagnóstico

- La colección `answer_version` (por `connection_record_id`) guarda cada
  versión del registro con `updated_by_name` y `properties.device_properties`:
  sirve para saber quién cambió qué y desde dónde.
- El contenido de una plantilla no se puede bajar por API con APIKEY
  (`/api/infosync/templates/<id>/` responde 300): pide la copia local.
