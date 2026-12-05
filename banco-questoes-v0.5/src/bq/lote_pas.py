import sys,json
sys.path.insert(0,'src')
from pathlib import Path
from bq.extract.pas import extrair_pas
from bq.extract.pipeline import salvar_jsonl
sel=json.load(open('data/pas/selecao.json'))
res=[]
for x in sel:
    if x['prova_paginas']<=4 or 'CAPA' in x['desc'].upper():
        res.append({'prova':x['prova'],'pulado':'parte1_ou_capa'}); continue
    try:
        qs,r=extrair_pas(x['prova_local'],x['gabarito_local'],ano=x['ano'],etapa=x['etapa'],periodo=x['periodo'],
                         url_prova='https://cdn.cebraspe.org.br/'+x['prova'],url_gab='https://cdn.cebraspe.org.br/'+x['gabarito'],dir_midias=Path('data/midias/PAS'))
    except Exception as e:
        res.append({'prova':x['prova'],'erro':repr(e)}); continue
    out=f"data/jsonl/pas_{x['periodo'].replace('/','_')}_e{x['etapa']}.jsonl"
    salvar_jsonl(qs,Path(out))
    r.update(prova=x['prova'],periodo=x['periodo'],etapa=x['etapa'],ano=x['ano'],n=len(qs),jsonl=out)
    res.append(r); print(x['ano'],x['etapa'],x['periodo'],x['prova'][-30:],{k:v for k,v in r.items() if k not in('prova','jsonl','periodo')},flush=True)
json.dump(res,open('data/resumo_pas.json','w'),indent=1,ensure_ascii=False)
print('TOTAL',sum(r.get('n',0) for r in res),'VALIDADAS',sum(r.get('validadas',0) for r in res))
