---
name: clave10-work
description: Flujo de trabajo común de Clave 10 para cualquier cambio de código (fix, feature, refactor, perf) en addons, modules, lkf-sanic-apps, sdk-modules-sanic, clave10 o clave10-app. Úsala siempre que alguien traiga algo para trabajar, venga de donde venga — un hilo de Slack, una tarea de Notion, un mensaje describiendo un problema, una captura, la transcripción de un audio o video — con frases como "me reportaron que…", "no funciona…", "hay que agregar…", "arregla…", "trabajemos en…", aunque no digan "clave10-work". No es para deploy a producción ni para instalar scripts o formas en cuentas (eso es clave10-prod-update y clave10-account-scripts-sync).
---

# clave10-work

Todo el equipo trabaja los cambios con este mismo flujo. Sigue los pasos en
orden; si uno no aplica, dilo en una línea y sigue.

## 1. Entender la entrada

La entrada puede venir de cualquier lado:

- Link de Slack → lee el hilo completo con el MCP de Slack.
- Link o ID de Notion → léelo con el MCP de Notion.
- Captura de pantalla → léela.
- Audio o video → no los puedes procesar: pide la transcripción o un resumen.
- Texto libre → úsalo tal cual.

Resume en 3 a 5 líneas: qué pasa, en qué cuenta(s), qué módulo y qué se espera.

**¿Es cambio de código?** Antes de seguir, confirma la causa con datos (código,
Mongo de solo lectura con `clave10-mongo`, configuración de la cuenta). Si resulta que es
configuración de la cuenta, un dato mal capturado o un uso esperado del
sistema, **termina aquí** sin rama ni PR y entrega:

- El diagnóstico en 2 a 4 líneas, con la evidencia (registro, campo, archivo).
- Una respuesta lista para pegarle a soporte o al cliente, en lenguaje
  sencillo, que diga qué configurar y dónde.

No mandes esa respuesta tú; el usuario decide si y dónde la publica. Un dato
mal capturado no se arregla con una guarda en el código.

Si sí es código, decide el tipo: `fix`, `feat`, `refactor` o `perf`. Si no es
claro, pregúntalo.
Luego lee la referencia del tipo:

- `fix` → `references/fix.md`
- `feat` → `references/feature.md`
- `refactor` / `perf` → `references/feature.md`, sin la parte de reglas de negocio

## 2. Preguntar lo mínimo

Máximo 3 preguntas, solo las que bloquean el plan. Lo que puedas averiguar tú
—leyendo código, la knowledge (`lkf_search`), Mongo de solo lectura con `clave10-mongo`— averígualo
en vez de preguntarlo.

## 3. Plan (plan mode)

Entra a plan mode. El plan incluye:

- Repos que toca y la rama. Misma rama en todos los repos del cambio:
  - con folio de tarea: `tipo/folio` (ej. `fix/2612-1796`)
  - sin folio: `tipo/descripcion-corta` (ej. `fix/salida-sin-caseta`)
- Archivos y funciones a cambiar.
- Si toca front y back: el back va primero y compatible con el front actual.
- Cómo se va a probar: qué tests, en qué cuenta.
- Si el cambio deja desactualizada la knowledge de lkf-claude.

No escribas código hasta que el usuario apruebe el plan.

**Worktree (opcional).** Si el checkout tiene cambios sin commit que no son de
esta tarea, o el usuario quiere trabajar aislado, ofrece hacerlo con
`/lkf-claude:worktree`. Si no, crea la rama en el repo normal.

## 4. Implementar

- Consulta `lkf-knowledge` antes de escribir código del SDK.
- Sin lógica de negocio en scripts: va en `*_utils` o en el model del módulo.
- `modules`: los cambios generales van a master; nunca cherry-pick a ramas de
  cuenta.
- Criterios ya decididos (obligatorios, configurables, deshabilitar ≠ borrar,
  guardas, funciones delicadas): `lkf_get("decisiones_de_diseno")`.

## 5. Probar en local

- Back: `./lkf test`. Agrega o ajusta unitarios para lo que cambiaste.
- Front: `yarn test` y `yarn build`.
- Si algo falla, corrige y repite. No sigas con pruebas en rojo.

## 6. Revisión del subagente

Lanza el agente `clave10-revisor` (subagent_type `lkf-claude:clave10-revisor`)
con:

- el resumen del paso 1,
- el plan aprobado,
- el diff de cada repo (`git diff master...HEAD`).

NO le pases esta conversación ni cómo llegaste al código: tiene que revisarlo
sin ese contexto.

- **Bloqueantes** → corrígelos, vuelve a probar (paso 5) y lanza un revisor
  nuevo.
- Máximo 3 vueltas. Si en la tercera sigue habiendo bloqueantes, detente y
  avisa al usuario: probablemente el problema es de diseño, no de código.
- **Sugerencias** → van al PR como pendientes; no bloquean.

## 7. Commit y PR

- Muestra la lista de archivos y el mensaje; espera el OK del usuario antes de
  commit y push.
- Commit solo de rutas explícitas (`git add <ruta>`), nunca `git add -A` ni
  `git add .`.
- Ramas de cuenta en `modules`, punteros de submódulos y front desde master:
  `lkf_get("git_ramas_y_commits")`.
- Sin líneas `Co-Authored-By` de Claude en commits ni en PRs.
- **`clave10` y `clave10-app`**: ni push de la rama ni PR sin **doble
  confirmación** explícita del usuario (regla 6 del CLAUDE.md de lkf-claude;
  ver `knowledge/conventions/pull_requests.md`). Si no la da, termina con el
  commit local y dile qué falta.
- Abre el PR con este cuerpo:

  ```markdown
  ## Qué
  <el cambio en 1 a 3 líneas>

  ## Origen
  <link o resumen de la entrada>

  ## Cómo se probó
  <comandos y resultado>

  ## Revisión
  <vueltas del revisor y sugerencias pendientes>

  ## Deploy
  <repos en orden (back primero), qué necesita cada uno y cuentas afectadas>
  ```

  Para la sección Deploy usa `lkf_get("deploy_y_rollout")`. Si tocaste
  scripts de `modules` o `*_sdk.py`, lista los archivos: no llegan a ninguna
  cuenta hasta instalarlos.

- No esperes al CI de GitHub: reporta el link del PR y termina.
