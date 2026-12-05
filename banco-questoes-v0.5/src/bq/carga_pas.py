import json,sys,hashlib
sys.path.insert(0,'src')
from bq.models import Questao
from bq.db.carregador import carregar
DSN="postgresql://bq:bq@localhost/bq"
tot=0
for r in json.load(open('data/resumo_pas.json')):
    if not r.get('n'): continue
    qs=[Questao.model_validate_json(l) for l in open(r['jsonl'])]
    sel=[x for x in json.load(open('data/pas/selecao.json')) if x['prova']==r['prova']][0]
    gdoc={"url":qs[0].fonte_gabarito,"sha256":qs[0].hash_gabarito,"storage_key":sel['gabarito_local']}
    tot+=carregar(DSN,qs,fonte_id='unb_cebraspe',url_origem=qs[0].fonte_pdf,storage_key=sel['prova_local'],
                  gabarito_doc=gdoc,edicao='PAS',fase=str(r['etapa']))['inseridas']
print('PAS carregadas',tot)
