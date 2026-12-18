# Favoritos (`fav`) en los formularios

> En un form de LinkaForm, `<fav>` decide qué se ve en la **tabla de registros**
> (cada campo favorito es una columna) y en el **detalle** del registro.

## Regla

- **Grupo repetitivo (`field_type: group`): `<fav>False</fav>`** cuando va a
  guardar mucha información (comentarios, historial, renglones de detalle). Con
  `True`, el grupo y todas sus filas se vuelcan en la tabla y la rompen.
- **Campos dentro del grupo: `<fav>True</fav>`** los que se quieren ver en el
  detalle. Ahí sí van favoritos: marcan lo que se muestra del grupo en el detalle.
- Campos sueltos (fuera de un grupo): favorito si deben salir como columna de
  la tabla; no lo son los textos largos, las descripciones ni los archivos.
- Para bloques de catálogo (`catalog`), el favorito va en el `catalog-select`
  que se ve, no en el bloque.

## Cómo aplicarlo

1. Al crear un form con un grupo repetitivo, ponle `fav` en False y a sus campos
   en True.
2. Al ajustar favoritos desde LinkaForm, bajar el form (`lkfaddons.py download -m
   <modulo> -i forms -id <id>`) y copiar solo los `fav` cambiados al XML del
   repo, no el archivo completo (el downloader deja ids de catálogo sueltos en
   lugar de las plantillas `{{ catalog.x.obj_id }}`).
3. Subir `updated_at` y `<description>version: N</description>` del form (ver
   `form_versioning.md`).

Ejemplo: Tareas (`operaciones`), grupo Comentarios con `fav` False y sus campos
(Comment, Autor, Fecha, Tipo, Evento, Detalle...) en True.
