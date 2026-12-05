import json,sys
sys.path.insert(0,'src')
from bq.models import Questao
from bq.db.carregador import carregar
tot=0
for r in json.load(open('data/resumo_ita.json')):
    if not r.get('n'): continue
    qs=[Questao.model_validate_json(l) for l in open(r['jsonl'])]
    tot+=carregar("postgresql://bq:bq@localhost/bq",qs,fonte_id='ita',url_origem=r['url'],storage_key=r['local'],
                  gabarito_doc={"url":r['gab_url'],"sha256":r['gab_sha'],"storage_key":r['gab_local']},fase='1')['inseridas']
print('ITA carregadas',tot)
