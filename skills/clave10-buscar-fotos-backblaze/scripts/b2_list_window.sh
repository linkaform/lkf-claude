#!/usr/bin/env bash
# Lista (solo lectura) los archivos subidos a una carpeta de B2 en una ventana de tiempo UTC.
# El nombre de cada archivo es un ObjectId: sus primeros 8 hex = timestamp de subida,
# asi que la ventana se traduce a prefijos de nombre y se lista con wildcard.
#
#   b2_list_window.sh "2026-09-13 15:36" "2026-09-13 15:45" [carpeta]
#
# carpeta default: la de uploads de Clave10 (form 116852 / field 660459dd... de la cuenta 126)
set -euo pipefail
FROM="$1"; TO="$2"
DIR="${3:-public-client-126/116852/660459dde2b2d414bce9cf8f}"
PREFIXES=$(python3 - "$FROM" "$TO" <<'EOF'
import sys, datetime as d
f = lambda s: int(d.datetime.strptime(s, '%Y-%m-%d %H:%M').replace(tzinfo=d.timezone.utc).timestamp())
a, b = f(sys.argv[1]), f(sys.argv[2])
# prefijo de 6 hex = bloques de 256 s
print(' '.join(sorted({('%08x' % t)[:6] for t in range(a, b + 1, 60)} | {('%08x' % b)[:6]})))
EOF
)
cd ~
for p in $PREFIXES; do
  b2 ls --long --recursive --with-wildcard "b2://app-linkaform/$DIR/$p*"
done | grep -v '\.thumbnail$' | sort -k3,4
