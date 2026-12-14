# Decisiones de diseño ya tomadas

> Criterios que el equipo ya decidió. Aplícalos sin volver a preguntarlos.

## Back

- **Obligatorios en la forma o en el front, no en el back.** Un campo nuevo
  obligatorio va con `required` en la forma o validado en el front web; el
  script solo lo mapea (`data.get('x') or ''`). Si el back lo exige, la app
  móvil (que tarda en actualizarse) deja de poder guardar. Si mobile aún no
  lo manda, créalo con `required: False`.
- **Valores de negocio configurables.** Horas, montos, límites y textos que
  dependen del cliente van en una forma de configuración. Si el campo aún no
  existe, usa una constante única con nombre (`COMIDA_HORAS`), dilo como
  temporal y anota el campo que la reemplazaría.
- **Dato mal capturado = configuración.** Si la causa es un dato del cliente,
  la respuesta es a soporte (qué registro, quién lo capturó, qué falta); no se
  agregan filtros ni validaciones en el código salvo que se pida.
- **Guardas de seguridad contra la fuente real.** Una guarda que evita
  escrituras en prod compara contra la variable que de verdad decide a dónde
  va la petición (el HOST del cliente de red), no contra una señal paralela
  que "debería" coincidir. Verifícalo en el código, no por el nombre.
- **Funciones delicadas** (sync, rondines, permisos, migraciones): antes de
  cambiarlas o borrarlas, `git log -S` en addons y modules, busca llamadas en
  todas las ramas de `modules`, en Sanic, en el front y en la app, y compara
  con la copia de Sanic. Un error que parece basura puede estar evitando una
  escritura masiva. Si es de otra persona, pregúntale.

## Front

- **Deshabilitar no es borrar.** "Deshabilita X" = visible, con controles
  `disabled` y un aviso ("Todavía no disponible"). "Quita/oculta/borra X" =
  sacarlo. Si hay duda, pregunta.
- **Guardado explícito.** En editores, nada se manda al servidor hasta el
  botón "Guardar". Un botón que solo aplica en memoria no dice "Guardar":
  usa "Aplicar" o "Listo".
- **Acciones destructivas con impacto a la vista.** Antes de borrar o
  reemplazar datos reales, muestra el número de registros afectados y pide
  una confirmación explícita (checkbox "entiendo que esto borra…"), no solo
  un botón rojo.
- Ante dos opciones, la simple y predecible gana sobre la "inteligente"
  (p. ej. reemplazar un catálogo completo en vez de un merge).

## Pruebas contra cuentas reales

- Usa usuarios de prueba conocidos y vacíos, y deja todo como estaba.
- Datos de prueba con prefijo `zz_test_` y bórralos al terminar.
- Nunca dejes datos de prueba visibles en producción, ni en cuentas internas
  que se usan en vivo.
