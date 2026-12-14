# coding: utf-8
"""Consultas de solo lectura a la Mongo de una cuenta de Clave10.

Corre dentro de lkf-addons (el wrapper `mro` lo manda por stdin) y carga la cuenta
desde secrets/accounts.ini sin tocar current_domain ni la rama de modules.

    mro <dominio> find '<filtro>' [--limit N] [--fields a,b] [--sort campo:-1]
    mro <dominio> count '<filtro>'
    mro <dominio> distinct <campo> ['<filtro>']
    mro <dominio> aggregate '<pipeline>'
    mro <dominio> collections
"""
import argparse
import json
import sys

sys.path.insert(0, '/srv/scripts/addons/config')

OPS = ('find', 'count', 'distinct', 'aggregate', 'collections')
PROHIBIDOS = ('$out', '$merge', '$function', '$where', '$accumulator')
MAX_LIMIT = 500
MAX_TIME_MS = 30000


def _err(msg):
    sys.stderr.write('mongo_ro: %s\n' % msg)
    sys.exit(2)


def _json(txt, nombre):
    from bson import json_util
    try:
        return json_util.loads(txt)
    except ValueError as e:
        _err('%s no es JSON valido: %s' % (nombre, e))


def _revisar(obj):
    def llaves(o):
        if isinstance(o, dict):
            for k, v in o.items():
                yield k
                yield from llaves(v)
        elif isinstance(o, list):
            for v in o:
                yield from llaves(v)
    malos = sorted({k for k in llaves(obj) if k in PROHIBIDOS})
    if malos:
        _err('no permitido en solo lectura: %s' % ', '.join(malos))


def _cargar_cuenta(dominio):
    # local_settings imprime y autentica la cuenta activa; se manda a stderr para
    # que stdout quede solo con el resultado.
    stdout, sys.stdout = sys.stdout, sys.stderr
    try:
        import local_settings as ls
        from settings import settings
        from uts import update_settings
        if not hasattr(ls, '_cat'):
            _err('tu config/local_settings.py no lee secrets/accounts.ini; '
                 'pide al equipo la version actual')
        if not ls._cat.has_section(dominio):
            _err('el dominio %s no esta en accounts.ini' % dominio)
        for k, v in ls._cat.items(dominio):
            if k not in ls._META:
                settings.config[k.upper()] = v
        settings.config.pop('MONGODB_PASSWORD', None)
        settings = update_settings(settings)
    finally:
        sys.stdout = stdout
    esperado = ls._cat.get(dominio, 'account_id')
    if str(settings.config.get('ACCOUNT_ID')) != str(esperado):
        _err('ACCOUNT_ID del API (%s) no coincide con accounts.ini (%s)' % (
            settings.config.get('ACCOUNT_ID'), esperado))
    return settings, ls.ENV


def main():
    p = argparse.ArgumentParser(prog='mro', description='Mongo de solo lectura por cuenta')
    p.add_argument('dominio')
    p.add_argument('op', choices=OPS)
    p.add_argument('args', nargs='*')
    p.add_argument('--coll', default='form_answer')
    p.add_argument('--limit', type=int, default=20)
    p.add_argument('--fields', help='campos a proyectar, separados por coma')
    p.add_argument('--sort', help='campo:1 o campo:-1')
    a = p.parse_args()

    if a.op == 'distinct':
        if not a.args:
            _err('distinct pide el campo')
        campo, filtro = a.args[0], _json(a.args[1], 'filtro') if len(a.args) > 1 else {}
    elif a.op == 'aggregate':
        if not a.args:
            _err('aggregate pide el pipeline')
        filtro = _json(a.args[0], 'pipeline')
        if not isinstance(filtro, list):
            _err('el pipeline debe ser una lista')
    else:
        filtro = _json(a.args[0], 'filtro') if a.args else {}
    _revisar(filtro)
    limit = max(1, min(a.limit, MAX_LIMIT))

    settings, env = _cargar_cuenta(a.dominio)

    from bson import json_util
    from pymongo import ReadPreference
    from linkaform_api.network import Network

    stdout, sys.stdout = sys.stdout, sys.stderr
    try:
        db = Network(settings).get_user_connection()['db']
    finally:
        sys.stdout = stdout
    sys.stderr.write('cuenta: %s (%s) · %s · %s\n' % (
        a.dominio, settings.config['ACCOUNT_ID'], env, a.coll))

    if a.op == 'collections':
        res = sorted(db.list_collection_names())
    else:
        coll = db.get_collection(a.coll, read_preference=ReadPreference.SECONDARY_PREFERRED)
        if a.op == 'find':
            proj = {f: 1 for f in a.fields.split(',')} if a.fields else None
            cur = coll.find(filtro, proj).limit(limit).max_time_ms(MAX_TIME_MS)
            if a.sort:
                campo, _, orden = a.sort.partition(':')
                cur = cur.sort(campo, int(orden or 1))
            res = list(cur)
        elif a.op == 'count':
            res = coll.count_documents(filtro, maxTimeMS=MAX_TIME_MS)
        elif a.op == 'distinct':
            res = coll.distinct(campo, filtro, maxTimeMS=MAX_TIME_MS)
        else:
            res = list(coll.aggregate(filtro, maxTimeMS=MAX_TIME_MS))
            if len(res) > limit:
                sys.stderr.write('(%s resultados, mostrando %s)\n' % (len(res), limit))
                res = res[:limit]

    print(json_util.dumps(res, indent=2, ensure_ascii=False,
                          json_options=json_util.RELAXED_JSON_OPTIONS))


if __name__ == '__main__':
    main()
