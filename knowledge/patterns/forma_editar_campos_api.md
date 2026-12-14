# Editar campos de una forma instalada por API

> Cambiar solo propiedades de campos (required, default, label…) de una forma
> ya instalada, sin `lkfaddons install` y sin pisar plantillas, reglas ni
> workflow de la cuenta. Para reinstalar la forma completa ver
> `operacion/operacion_formas.md`.

## Receta

1. **Respaldo** a una carpeta local por cuenta y fecha:
   `get_form_to_duplicate(fid, jwt_settings_key='JWT_KEY')`, `get_form_rules`,
   `get_form_workflows` (también con JWT), `get_pdf_templates`,
   `get_form_id_fields`.
2. **Bajar** con `get_form_to_duplicate` (con `JWT_KEY`): trae los
   `field_id`. **No uses `download_form`** (`/form_data/download/`): no trae
   `field_id` y subirlo regeneraría los ids.
3. Quita `fields`, quita todas las llaves `$$hashKey` y edita solo lo
   necesario en `form_pages[].page_fields[]`, ubicando el campo por
   `field_id` (assert de que existe uno solo y de su label).
4. Sube con `create_form(j)` con `j['form_id'] = fid` (POST `/form_data/`, el
   mismo camino que usa `lkfaddons install`). No toca reglas ni workflow.
5. **Verifica** con `get_form_id_fields`: cambió `updated_at` y el flag, mismo
   número de campos, workflow y plantillas iguales.

## Trampas

- El POST tarda de 30 s a más de 7 min según la cuenta. Un 504 o una espera
  larga no es fallo: el back guarda antes de responder. Revisa el paso 5
  antes de reintentar.
- Script en `lkf-addons`: carga la cuenta con su sección de
  `local_settings._cat` + `uts.update_settings(settings)` (hace falta para
  `JWT_KEY`). **Un proceso por cuenta**: reusar el proceso entre cuentas
  falla en el assert de `ACCOUNT_ID`.
- Antes de tocar varias cuentas: chequeo de solo lectura en todas primero,
  luego escribir una por una.

## Catálogos: el `updated_at` manda

`install_catalog` compara `LKFModules.item_version` con el `<updated_at>` de
la plantilla XML del catálogo. Si son iguales, se salta el catálogo **en
silencio**, y `-f` / `-id` no fuerzan catálogos. Si agregas campos a un
catálogo, sube su `<updated_at>` (igual que con las formas, ver
`conventions/form_versioning.md`).
