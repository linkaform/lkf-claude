"""Lista archivos de la carpeta de uploads de Clave10 cuyo nombre empieza con un prefijo de ObjectId.
Uso: b2fast.py <prefijo_hex> [<prefijo_hex> ...]  -> imprime: nombre  tamaño  upload_ms"""
import sys, time
from b2sdk.v2 import B2Api, SqliteAccountInfo
DIR = 'public-client-126/116852/660459dde2b2d414bce9cf8f/'
api = B2Api(SqliteAccountInfo())
bucket = api.get_bucket_by_name('app-linkaform')
for pfx in sys.argv[1:]:
    t = time.time(); start = DIR + pfx; n = 0
    while start:
        r = api.session.list_file_names(bucket.id_, start_file_name=start, max_file_count=1000, prefix=DIR + pfx)
        for f in r['files']:
            if not f['fileName'].endswith('.thumbnail'):
                print(f['fileName'].rsplit('/', 1)[1], f['contentLength'], f['uploadTimestamp']); n += 1
        start = r.get('nextFileName')
    print('# prefijo', pfx, n, 'archivos en %.1fs' % (time.time() - t), file=sys.stderr)
