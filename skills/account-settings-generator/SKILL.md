---
name: account-settings-generator
description: >
  Genera un archivo account_settings.py con la plantilla estándar de Clave10/Linkaform
  (bloques de mongo prod/preprod/local + dict config con USERNAME, APIKEY, PROTOCOL, HOST,
  MONGODB_*, USER_ID, ACCOUNT_ID, COUCH_USER, COUCH_PASSWORD, OPENROUTER_API_KEY). Úsala
  siempre que pidan "crear un account_settings.py", "generar el settings de la cuenta X",
  "necesito el archivo de conexión para el cliente Y", "dame el account_settings para
  infosync_scripts/<Cliente>", o cuando se esté dando de alta un cliente/cuenta nueva y necesite
  el script de credenciales para conectarse a esa cuenta (API + Mongo + CouchDB + OpenRouter).
  No la uses para actualizar scripts de módulos ya instalados en una cuenta (esa es la skill
  `clave10-account-scripts-sync`) ni para actualizar el contenedor de producción (esa es
  `clave10-prod-update`) — esta skill solo crea el archivo de credenciales/config en sí.
---

# Generador de account_settings.py

## Qué es este archivo

`account_settings.py` es el script de credenciales que usan las herramientas de
infosync/Clave10 para conectarse a la API de Linkaform, a Mongo y a CouchDB de una
cuenta de cliente específica. Cada cliente tiene el suyo, normalmente en
`infosync_scripts/<Cliente>/account_settings.py`. No hay un registro central de estos
datos (a diferencia de `accounts.json` en la skill `clave10-account-scripts-sync`) — los
datos se piden en el momento cada vez que se genera uno.

## Plantilla exacta

Usa `references/template.py` tal cual, solo sustituyendo los placeholders entre `{{ }}`.
Mantén el formato exacto: comillas simples, 4 espacios de indentación en el dict, y los
tres bloques de mongo (prod/preprod/local) siempre presentes como referencia — solo el
bloque del entorno activo va descomentado, los otros dos quedan comentados con `#`.

Los placeholders `{{PROD_COMMENT}}`, `{{PREPROD_COMMENT}}` y `{{LOCAL_COMMENT}}` van al
inicio de cada línea de `mongo_hosts`/`mongo_port`: en el bloque activo sustitúyelos por
cadena vacía, en los otros dos por `# ` (con espacio). Solo un bloque queda activo a la vez.

## Datos a pedir (si no los dio ya en su mensaje)

1. **Cliente/cuenta y ruta destino** — normalmente `infosync_scripts/<Cliente>/account_settings.py`
   dentro de `~/lkf/` (`infosync_scripts` NO se mudó a `~/clave10-sdk`, sigue en `~/lkf`). Si no dan la ruta, pregúntala; no asumas un cliente.
2. **ACCOUNT_ID** (entero). De aquí se derivan dos campos, no los preguntes por separado:
   - `USER_ID` = mismo valor que `ACCOUNT_ID`
   - `MONGODB_USER` = `'account_<ACCOUNT_ID>'`
3. **Entorno** (prod / preprod / local) — default **prod** si no se especifica. Determina
   qué bloque de `mongo_hosts`/`mongo_port` queda descomentado.
4. **USERNAME** — usuario de Linkaform para esa cuenta.
5. **APIKEY** — API key de Linkaform de esa cuenta.
6. **PROTOCOL** y **HOST** — pregúntalos explícitamente, no los derives solo del entorno
   mongo (en la práctica no siempre coinciden: se puede apuntar a Mongo de prod mientras
   se prueba contra un HOST local, o viceversa). Como referencia de valores típicos vistos
   en cuentas reales:
   - local/dev: `PROTOCOL='http'`, `HOST='localapp.linkaform.com:8080'`
   - prod: `PROTOCOL='https'`, `HOST='app.linkaform.com'`
   - preprod: `PROTOCOL='https'`, `HOST='preprod.linkaform.com'`
   Ofrece el valor típico del entorno elegido como default, pero confirma en vez
   de asumir silenciosamente si no lo mencionó.
7. **IS_USING_APIKEY** — default `False` si no se especifica.
8. **COUCH_USER** y **COUCH_PASSWORD** — credenciales de CouchDB de esa cuenta.
9. **OPENROUTER_API_KEY** — key de OpenRouter para esa cuenta.

No inventes ningún valor de credencial (APIKEY, COUCH_PASSWORD, OPENROUTER_API_KEY,
etc.) — si no los dan, pregúntalos. Es aceptable derivar únicamente `USER_ID` y
`MONGODB_USER` como se indica arriba, porque son mecánicos, no secretos nuevos.

## Al generar el archivo

- El archivo siempre se llama exactamente `account_settings.py`.
- Este archivo contiene secretos reales en texto plano (APIKEY, COUCH_PASSWORD,
  OPENROUTER_API_KEY) — es el patrón normal ya usado en decenas de cuentas existentes
  bajo `infosync_scripts/`, así que no hace falta pedir confirmación extra para
  escribirlo. Sí vale la pena avisar en una línea que el archivo generado contiene
  secretos, por si hay que revisar permisos o `.gitignore` en esa carpeta.
- Si ya existe un `account_settings.py` en la ruta destino, avisa antes de sobrescribirlo
  (podría ser el de otra cuenta o tener datos que no se quieren perder).
