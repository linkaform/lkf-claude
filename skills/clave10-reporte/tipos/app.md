# Tipo: App

Problemas en la aplicación móvil de Clave10. Campos definidos con Gerardo;
no agregar otros.

## Campos

Obligatorios:
- **Versión de la app**
- **Usuario padre** — correo de la cuenta principal, p. ej. `seguridad@linkaform.com`.
- **Usuario hijo** — correo de quien usa la app, p. ej. `pedro@seguridad.com`.
- **Descripción del problema**
- **Capturas o video representando el bug** — sin esto no se arma el
  reporte. Vale cualquiera de dos formas:
  - confirma que tiene captura/video y lo adjuntará en Slack, o
  - pasa el **link al registro de Linkaform** donde subieron la evidencia
    (es lo más común: ahí suelen venir el video y demás).
- **Modelo y sistema operativo** — el sistema (Android / iOS) es
  obligatorio; el modelo del celular es opcional (si no lo da, se pone solo
  el sistema).

Opcionales:
- **Conexión** — WiFi, datos u offline.
- **Señal** — buena / mala.

## Formato del mensaje

Formato de Slack (`*negritas*`). Omite las líneas de opcionales que no se
dieron. Sin modelo, la línea de dispositivo lleva solo el sistema.

```
@Clave10Bot *Reporte · App*

*Descripción del problema:* <descripción>

*Versión de la app:* <versión>
*Usuario padre:* <correo>
*Usuario hijo:* <correo>
*Modelo y sistema operativo:* <modelo> · <Android/iOS>
*Conexión:* <WiFi / Datos / Offline>
*Señal:* <buena / mala>
*Capturas/video:* <Adjuntas en el mensaje / link al registro de Linkaform>
```
