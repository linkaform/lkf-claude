# Tests unitarios en `sdk_testing`

> Reglas para escribir unitarios (pytest): un test por caso sin parametrize, esperas con tope, asserts que no
> dependen de la redacción y qué va en `test_unit_cases.py`.

## Un test por caso, sin `parametrize`

No uses `@pytest.mark.parametrize`. Cada caso es su propia función:

- El nombre dice el caso: `test_no_entra_un_empleado_vetado`, no `test_acceso[vetado]`.
- El cuerpo común va en un helper a nivel de módulo, no en una función dentro del test. Su docstring explica
  qué cuida y qué pasa si falla.
- Cada test lleva su docstring corto (con el `TB-NNN` si tiene) y sus markers: `unit`, `target("<función>")` y
  `back("sanic")` si solo existe en Sanic.

```python
def estatus_del_documento(acc, mocker, decisiones):
    """Rechazado si cualquiera rechazó. Si falla, un documento rechazado se ve Aceptado."""
    f = acc.ctr_f["documentos_de_cumplimiento"]
    return acc._doc_estatus({f["aprobaciones"]: [{f["aprobacion_decision"]: d} for d in decisiones]})


@pytest.mark.unit
@pytest.mark.target("_doc_estatus")
def test_un_documento_sale_rechazado_si_un_solo_cliente_lo_rechazo(accesos_no_api, mocker):
    """TB-406: basta un rechazo."""
    assert estatus_del_documento(accesos_no_api, mocker, ["aprobado", "rechazado"]) == "Rechazado"
```

Así la salida dice qué caso falló y cada caso se puede ligar a su ficha de Notion.

## Solo casos que cambian el comportamiento

Si dos casos pasan por el mismo camino y solo cambia el dato (status 400 y 404, `{}` y `[]`), deja uno: de
preferencia, el que manda el front o la app. Un límite (30 y 31 días) sí son dos casos.

## Qué va en `test_unit_cases.py`

`./lkf test` corre solo `<seccion>/unit/test_unit_cases.py`. Ese archivo lleva **máximo 10 tests**: el caso
principal de cada `TB-NNN`. Los demás casos van en otro archivo de `unit/` y se corren a mano. Al mover o quitar
casos, dilo en el PR: `./lkf test` deja de cubrirlos.

Si tu test cubre una función nueva, agrégala al `C10_TRIGGERS` de ese archivo: es lo que liga la función con la
sección. Si no está en ninguna lista, en addons corren todas las secciones y en Sanic no corre ninguna.

## Toda espera lleva tope

Un `while`, un `Event.wait()` o un candado sin límite no falla: congela la corrida y los tests que siguen no
corren.

```python
limite = time.monotonic() + 2
while service.CANDADO.locked():
    if time.monotonic() > limite:
        service.CANDADO.release()   # es de la clase: si queda tomado, también falla lo que sigue
        pytest.fail("el candado se quedó tomado tras el error")
    await asyncio.sleep(0.01)
```

## No compares la redacción

En prompts de IA y textos largos, un assert con la frase exacta se pone rojo al cambiar una palabra o un
espacio. Revisa lo que importa:

- El texto del cliente va dentro de su etiqueta (`<indicaciones>`…`</indicaciones>`).
- El JSON que se le pide a la IA trae la llave (`'"indicaciones":' in prompt`).
- Los datos están. Si importa que vayan juntos, búscalos en el mismo renglón.

Un mensaje de error que ve el usuario sí se puede comparar, con la parte que lo distingue.

## Comprueba que el test falla

Antes de darlo por bueno, rompe el back en una copia y confirma que falla ese test y no otro. Un test que nunca
has visto en rojo puede no estar probando nada.

## Ver también

- `patterns/pytest_integration_docker.md`: correr pytest en Docker y pruebas de integración.
- Skill `buscar-tests`: qué tests ya cubren una función o un problema.
