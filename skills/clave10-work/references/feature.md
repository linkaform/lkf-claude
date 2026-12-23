# clave10-work · feature

Pasos propios de un feature (y de refactor/perf, sin la parte de reglas de
negocio). Se suman al flujo común de `SKILL.md`.

## Antes del plan

1. **Reutilizar.** Busca en la knowledge (`lkf_search`) y en el código si ya
   existe algo parecido: función en `*_utils`, componente del front, endpoint.
   Lee el código antes de decidir si se reutiliza o se hace nuevo.
2. **Reglas de negocio.** Pregunta lo que el plan necesita y no está claro:
   qué cuentas lo usan, qué pasa en los casos límite, quién lo ve.
3. **Valores configurables.** Montos, tiempos, límites y textos que dependen
   del cliente van en configuración, no fijos en el código.

## En el plan

- Diseño: qué piezas nuevas hay y dónde viven (back, front, forma, catálogo).
- Si toca una forma o un catálogo: chequeo de solo lectura en todas las cuentas
  antes de instalar nada. La instalación en cuentas no es parte de este flujo.
- Front + back: el back va primero y compatible con el front actual.
- Qué entra a la knowledge de lkf-claude si aparece un patrón nuevo
  (proponer `/lkf-claude:lkf-learn`).

## Al implementar

- Unitarios para la lógica nueva, con las reglas de `lkf_get("tests_unitarios")`:
  un test por caso sin `parametrize`, y en `test_unit_cases.py` solo los casos
  principales (máximo 10); los demás, en otro archivo de `unit/`.
