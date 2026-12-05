import sys,json,re
sys.path.insert(0,'src')
from pathlib import Path
from bq.extract.ita import extrair_ita, ler_gabarito_ita, DISCIPLINAS
from bq.extract.pipeline import salvar_jsonl
sel=json.load(open('data/selecao_ita.json'))
gabs={x['ano']:x for x in sel if x['arquivo'].startswith('gabarito')}
res=[]
for x in sel:
    if x['arquivo'].startswith('gabarito'): continue
    g=gabs.get(x['ano'])
    if not g: res.append({'arquivo':x['arquivo'],'erro':'sem gabarito'}); continue
    gab=ler_gabarito_ita(g['local'])
    m=re.match(r'(fisica|portugues|ingles|matematica|quimica)_',x['arquivo'])
    disc={'fisica':'fisica','portugues':'lingua_portuguesa','ingles':'lingua_estrangeira','matematica':'matematica','quimica':'quimica'}[m.group(1)] if m else None
    rot=m.group(1) if m else 'fase1'
    try:
        qs,st=extrair_ita(x['local'],gab,ano=x['ano'],disciplina=disc,url=x['url'],url_gab=g['url'],h_gab=g['sha256'],dir_midias=Path('data/midias/ITA'),rotulo=rot)
    except Exception as e:
        res.append({'arquivo':x['arquivo'],'erro':repr(e)}); print('ERRO',x['arquivo'],repr(e)); continue
    out=f"data/jsonl/ita_{x['ano']}_{rot}.jsonl"; salvar_jsonl(qs,Path(out))
    st.update(arquivo=x['arquivo'],ano=x['ano'],jsonl=out,url=x['url'],gab_url=g['url'],gab_local=g['local'],gab_sha=g['sha256'],local=x['local'],n_gab=len([k for k in gab if k[0]==disc]))
    res.append(st); print(x['ano'],rot,{k:st[k] for k in ('lidas','n','validadas','sem_alternativas','sem_gabarito','n_gab')},flush=True)
json.dump(res,open('data/resumo_ita.json','w'),indent=1)
print('TOTAL',sum(r.get('n',0) for r in res),'VAL',sum(r.get('validadas',0) for r in res))
