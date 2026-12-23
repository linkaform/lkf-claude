# clave10-work · fix

Pasos propios de un fix. Se suman al flujo común de `SKILL.md`.

## Antes del plan

1. **Reproducir.** Antes de tocar nada, confirma el problema: busca el registro
   o los datos en la cuenta afectada (Mongo de solo lectura con `clave10-mongo`) o corre el script
   o endpoint en local. Si no se reproduce, dilo y pregunta antes de seguir.
2. **Causa, no síntoma.** Sigue el flujo hasta encontrar dónde se origina el
   dato o el error. Un `if` que esconde el valor malo no es un fix.
3. **Otras cuentas.** Revisa si las demás cuentas tienen el mismo dato o el
   mismo código. Si el problema es un dato mal capturado, es configuración del
   cliente: no se arregla con una guarda en el front.
4. **Historia.** En funciones delicadas (sync, rondines, turnos, accesos),
   revisa `git log` de la función y quién la llama antes de proponer el cambio.

## En el plan

- La causa encontrada, con archivo y línea.
- El fix mínimo que la corrige.
- Si hay datos ya dañados en alguna cuenta: cómo se corrigen. Eso va aparte y
  se confirma con el usuario; no se corrige desde el fix.

## Al implementar

- Primero escribe el test que falla con el bug y luego el fix que lo pone en
  verde. Reglas para escribirlo: `lkf_get("tests_unitarios")`.
