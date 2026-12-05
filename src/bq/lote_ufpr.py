"""UFPR (NC): prova de Conhecimentos Gerais publicada com o gabarito definitivo marcado (►)."""
import json, re, sys, collections
sys.path.insert(0, "src")
from pathlib import Path
from bq.extract.generico import extrair_generico
from bq.extract.pipeline import salvar_jsonl
idx = json.load(open("data/downloads_UFPR.json"))
res, tot = [], collections.Counter()
for u, v in sorted(idx.items()):
    ano = int(re.search(r"ps(\d{4})", u, re.I).group(1))
    qs, st = extrair_generico(v["local"], banca="UFPR", instituicao="Universidade Federal do Paraná (NC/UFPR)", ano=ano,
        prova=f"Processo Seletivo UFPR {ano} — Conhecimentos Gerais", rotulo="geral", url=u, gab=None, url_gab=u,
        h_gab=v["sha256"], dir_midias=Path("data/midias/UFPR"), marcador_resposta=True, modo_texto=True)
    out = Path(f"data/jsonl/ufpr_{ano}.jsonl"); salvar_jsonl(qs, out)
    res.append({"ano": ano, **st, "jsonl": str(out), "url": u, "local": v["local"], "gab_url": u, "gab_sha": v["sha256"], "gab_local": v["local"]})
    tot["n"] += st["n"]; tot["val"] += st["validadas"]; print(ano, st)
json.dump(res, open("data/resumo_ufpr.json", "w"), indent=1)
print("TOTAL", dict(tot))
