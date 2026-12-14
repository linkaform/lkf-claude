# coding: utf-8
#!/usr/bin/python

#####
# Made by Clave10
#####
from linkaform_api import settings
#prod
{{PROD_COMMENT}}settings.mongo_hosts = 'db2.linkaform.com:27017,db3.linkaform.com:27017,db4.linkaform.com:27017'
{{PROD_COMMENT}}settings.mongo_port = 27017
#preprod
{{PREPROD_COMMENT}}settings.mongo_hosts = 'dbs2.lkf.cloud:27918'
{{PREPROD_COMMENT}}settings.mongo_port = 27918
#local
{{LOCAL_COMMENT}}settings.mongo_hosts = '192.168.0.25:27017'
{{LOCAL_COMMENT}}settings.mongo_port = 27017

#settings.MONGODB_URI = 'mongodb://%s/'%(settings.mongo_hosts)
config = {
    'USERNAME' : '{{USERNAME}}',
    'APIKEY': '{{APIKEY}}',
    'PROTOCOL' : '{{PROTOCOL}}', #http or https
    'HOST' : '{{HOST}}',
    'MONGODB_PORT':settings.mongo_port,
    'MONGODB_USER': 'account_{{ACCOUNT_ID}}',
    'MONGODB_HOST': settings.mongo_hosts,
    'USER_ID' : {{ACCOUNT_ID}},
    'ACCOUNT_ID' : {{ACCOUNT_ID}},
    'IS_USING_APIKEY' : {{IS_USING_APIKEY}},
    'COUCH_USER':'{{COUCH_USER}}',
    'COUCH_PASSWORD':'{{COUCH_PASSWORD}}',
    'OPENROUTER_API_KEY':'{{OPENROUTER_API_KEY}}'
}

settings.config.update(config)
