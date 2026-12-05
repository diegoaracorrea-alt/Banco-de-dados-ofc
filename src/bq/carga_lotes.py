"""Carrega no PostgreSQL os lotes resumidos em data/resumo_<lote>.json. Uso: python src/bq/carga_lotes.py uece uem ufpr"""
import json, sys
sys.path.insert(0, "src")
from bq.models import Questao
from bq.db.carregador import carregar
FONTE = {"uece": "uece", "uem": "uem", "ufpr": "ufpr"}
for lote in sys.argv[1:]:
    tot = 0
    for r in json.load(open(f"data/resumo_{lote}.json")):
        if not r.get("n"):
            continue
        qs = [Questao.model_validate_json(l) for l in open(r["jsonl"])]
        url = r.get("url") or r.get("prova")
        tot += carregar("postgresql://bq:bq@localhost/bq", qs, fonte_id=FONTE[lote], url_origem=url, storage_key=r["local"],
                        gabarito_doc={"url": r["gab_url"], "sha256": r["gab_sha"], "storage_key": r["gab_local"]},
                        fase=str(r.get("fase", "1")))["inseridas"]
    print(lote, "carregadas", tot)
