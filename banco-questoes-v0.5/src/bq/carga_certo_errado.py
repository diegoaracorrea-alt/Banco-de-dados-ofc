import sys,hashlib
sys.path.insert(0,'src')
from bq.models import Questao
from bq.db.carregador import carregar
qs=[Questao.model_validate_json(l) for l in open('data/autorais/geradas_certo_errado.jsonl')]
h=hashlib.sha256(open('src/bq/gerar/templates.py','rb').read()+open('src/bq/gerar/templates2.py','rb').read()+b'ce').hexdigest()
for q in qs: q.hash_documento=h
r=carregar("postgresql://bq:bq@localhost/bq",qs,fonte_id='autoral',url_origem='gerador:templates certo_errado (semente 2027)',
           storage_key='src/bq/gerar/templates.py',gabarito_doc={"url":"gerador:templates certo_errado","sha256":hashlib.sha256((h+'gab').encode()).hexdigest(),"storage_key":"data/autorais/geradas_certo_errado.jsonl"},
           edicao='gerada_certo_errado')
print(r)
