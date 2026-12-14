"""Busca en la Mongo de una cuenta los registros que referencian un archivo de Backblaze.

Corre DENTRO del contenedor lkf-addons, sin cambiar la cuenta activa (no usa workwith):

    docker cp find_file_in_account.py lkf-addons:/tmp/find_file_in_account.py
    docker exec -w /srv/scripts/addons/config lkf-addons \
        python3 /tmp/find_file_in_account.py <dominio_accounts_ini> <account_id> <file_id> [all]

- file_id: el nombre del archivo sin extension (ObjectId de 24 hex), ej. 6aa6c0bb80ea51fd0ba021db
- Sin `all`: solo revisa registros creados/actualizados de -6h a +48h de la hora de subida
  (la hora sale del propio ObjectId). Con `all`: recorre todo form_answer.
- Solo lectura. No imprime APIKEY/JWT/passwords.
"""
import sys, configparser, json
from datetime import timedelta
sys.path.insert(0, '/srv/scripts/addons/config')
from account_settings import *  # noqa  (carga settings de la cuenta activa; se sobreescribe abajo)
from linkaform_api import settings, network
from bson import ObjectId

DOM, ACC, TARGET = sys.argv[1], int(sys.argv[2]), sys.argv[3]
FULL = 'all' in sys.argv[4:]

cat = configparser.ConfigParser(interpolation=None)
cat.read('/srv/scripts/addons/secrets/accounts.ini', encoding='utf-8')
for k, v in cat.items(DOM):
    if k not in ('branch_name', 'account_id'):
        settings.config[k.upper()] = v
for k in ('SESSION', 'USER', 'MONGODB_PASSWORD', 'APIKEY_JWT_KEY', 'MONGODB_URI'):
    settings.config.pop(k, None)
settings.config['JWT_KEY'] = ''
settings.config['API_KEY'] = settings.config['APIKEY']
settings.config['AUTHORIZATION_EMAIL_VALUE'] = settings.config['USERNAME']
settings.config['AUTHORIZATION_TOKEN_VALUE'] = settings.config['APIKEY']
settings.config['ACCOUNT_ID'] = ACC
settings.config['MONGODB_USER'] = 'account_%s' % ACC
print('usando', settings.config['USERNAME'], 'cuenta', ACC)

net = network.Network(settings)
db = net.get_user_connection()['client']['infosync_answers_client_%s' % ACC]
cr = db['form_answer']


def walk(o, path=''):
    if isinstance(o, dict):
        if 'file_url' in o:
            yield path, o
        for k, v in o.items():
            yield from walk(v, path + '/' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + '[%d]' % i)


ts = ObjectId(TARGET).generation_time.replace(tzinfo=None)
start, end = ts - timedelta(hours=6), ts + timedelta(hours=48)
q = {} if FULL else {'$or': [{'created_at': {'$gte': start, '$lte': end}},
                             {'updated_at': {'$gte': start, '$lte': end}}]}
n = hits = 0
for rec in cr.find(q, {'answers': 1, 'form_id': 1, 'folio': 1, 'created_at': 1, 'updated_at': 1}):
    n += 1
    if TARGET in json.dumps(rec.get('answers', {}), default=str):
        hits += 1
        print('=== MATCH', rec['_id'], 'form', rec.get('form_id'), 'folio', rec.get('folio'),
              'created', rec.get('created_at'), 'updated', rec.get('updated_at'))
        for p, f in walk(rec.get('answers', {})):
            print('   ', p, f.get('file_name'), f.get('file_url'))
print('subido', ts, '| revisados', n, '| matches', hits, '| modo', 'completo' if FULL else 'ventana %s..%s' % (start, end))
