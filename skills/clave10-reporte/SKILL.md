---
name: clave10-reporte
description: Arma un reporte de problema de Clave10 con estructura fija, listo para copiar y pegar en Slack con @Clave10Bot. Úsala cuando alguien de Soporte (Omar, Misael) quiera reportar un problema, error o falla de Clave10 — "quiero reportar algo", "a un cliente no le funciona…", "falla la app", "levanta un reporte", o invoque /clave10-reporte. Primero pregunta dónde surge el problema (web, app o configuración) y no sigue sin respuesta. Hoy solo está disponible el flujo de app.
---

# clave10-reporte

Convierte lo que cuenta la persona de Soporte en un reporte con estructura
fija que el equipo de desarrollo pueda atender sin tener que regresar a
preguntar. El resultado es **un mensaje para copiar y pegar** en Slack; la
skill no manda nada por su cuenta.

## 1. Dónde surge el problema (obligatorio)

Antes de cualquier otra cosa, pregunta dónde surge el problema con estas
opciones (si tienes herramienta de preguntas con opciones, úsala; si no,
muéstralas como lista numerada):

1. **App** — la aplicación móvil de Clave10
2. **Web** — clave10 en el navegador
3. **Configuración** — formas, catálogos, usuarios, permisos o setup de la cuenta

Reglas:
- **No continúes hasta que elija una.** Si responde otra cosa, contesta su
  duda si es breve y vuelve a hacer la pregunta.
- Si ya lo dijo claro en su primer mensaje ("en la app…"), confírmalo en
  una línea en vez de volver a preguntar.
- **Web y Configuración aún no están disponibles.** Dilo en una línea y
  sugiere reportarlo por Slack como siempre. No armes reporte.
- App → sigue con `tipos/app.md`.

## 2. Juntar los datos

Lee la plantilla del tipo elegido. Luego:

- Saca todo lo que ya venga en lo que contó la persona; no lo vuelvas a
  preguntar.
- Pide **todo lo que falte en un solo mensaje**, separando obligatorios y
  opcionales. Nada de una pregunta por turno.
- Si faltan obligatorios después de su respuesta, pide solo esos otra vez.
  Si de verdad no los sabe, se ponen como "No se sabe" — nunca inventes.
- Los opcionales no bloquean.
- Si la plantilla marca capturas/video como obligatorio, no armes el
  reporte hasta que la persona confirme que tiene al menos una o pase el
  link al registro de Linkaform donde está la evidencia. Explica que
  sin eso desarrollo no puede ver el error; no hay opción de "No se sabe".

## 3. Mostrar el reporte

Arma el mensaje con el formato de la plantilla y muéstralo **dentro de un
bloque de código** para que se copie fácil. El mensaje **siempre empieza
con `@Clave10Bot`**: sin la mención el bot no registra el reporte.
Debajo, en texto normal:

> Pégalo en Slack. Revisa que @Clave10Bot quede como mención (resaltado);
> si no, bórralo y escríbelo eligiéndolo de la lista que aparece al
> escribir @. Las capturas o el video adjúntalos en el mismo mensaje.

Si pide cambios, ajusta y vuelve a mostrar el bloque completo.

## Estilo

- Español, claro, sin tecnicismos de más; quien reporta no es dev.
- No diagnostiques ni propongas soluciones en el reporte: solo hechos.
- Respeta lo que dijo la persona; puedes ordenarlo y corregir ortografía,
  no cambiar el sentido.
