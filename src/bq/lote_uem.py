"""UEM (CVU): provas de somatória (01-02-04-08-16) do Vestibular (ve), Inverno (in) e PAS (E1–E3),
com o gabarito definitivo (questão, soma, alternativas corretas). Números repetidos com respostas
diferentes no gabarito (blocos de língua estrangeira) ficam sem gabarito."""
import json, re, sys, collections
sys.path.insert(0, "src")
from pathlib import Path
import pymupdf
from bq.extract.generico import extrair_generico
from bq.extract.pipeline import salvar_jsonl

def triplas(texto):
    return [(int(a), b, c.strip("-")) for a, b, c in re.findall(r"(?m)^\s*(\d{2})\s*\n\s*(\d{2})\s*\n\s*(\d{2}(?:-\d{2})*-?)\s*$", texto)]

def gab_de(trs):
    by = collections.defaultdict(set)
    for n, soma, _ in trs:
        by[n].add(soma)
    return {str(n): s.pop() for n, s in by.items() if len(s) == 1}

def main():
    idx = json.load(open("data/downloads_UEM.json"))
    base = "https://www.vestibular.uem.br/provas/"
    res, tot = [], collections.Counter()
    eventos = collections.defaultdict(dict)
    for u, v in idx.items():
        if not v.get("ok"): continue
        m = re.search(r"/provas/((ve|in|pas)(\d{2}))/([^/]+)$", u)
        if m: eventos[m.group(1)][m.group(4).lower()] = (u, v)
    for ev, arqs in sorted(eventos.items()):
        tipo, ano = re.match(r"(ve|in|pas)(\d{2})", ev).groups(); ano = 2000 + int(ano)
        kname = next((k for k in ("gabdef.pdf", "pasdef.pdf") if k in arqs), None)
        if not kname: continue
        ku, kv = arqs[kname]
        texto = "".join(p.get_text() for p in pymupdf.open(kv["local"]))
        if tipo == "pas":
            partes = re.split(r"ETAPA\s*(\d)", texto)
            secs = {int(partes[i]): partes[i + 1] for i in range(1, len(partes) - 1, 2)}
            provas = [(f"e{k}.pdf", gab_de(triplas(secs.get(k, "")))) for k in (1, 2, 3)]
        else:
            heads = re.findall(r"CONHECIMENTOS (GERAIS|ESPEC)", texto)
            if len(heads) > 1:  # caderno com várias provas por curso: só a Prova 1 (Conhecimentos Gerais)
                corte = re.split(r"CONHECIMENTOS ESPEC", texto)[0]
                provas = [("p1.pdf", gab_de(triplas(corte)))]
            else:
                provas = [("p1.pdf", gab_de(triplas(texto)))]
        for nome, gab in provas:
            if nome not in arqs or len(gab) < 10:
                res.append({"evento": ev, "prova": nome, "erro": "sem_prova_ou_gabarito"}); continue
            pu, pv = arqs[nome]
            rot = f"{ev}-{nome[:-4]}"
            nomeprova = {"ve": "Vestibular de Verão", "in": "Vestibular de Inverno", "pas": "PAS-UEM"}[tipo]
            try:
                qs, st = extrair_generico(pv["local"], banca="UEM", instituicao="Universidade Estadual de Maringá (CVU/UEM)",
                    ano=ano, prova=f"UEM {nomeprova} {ano}" + (f" — Etapa {nome[1]}" if tipo == "pas" else " — Prova 1"),
                    rotulo=rot, url=pu, gab=gab, url_gab=ku, h_gab=kv["sha256"], dir_midias=Path("data/midias/UEM"),
                    somatoria=True, modo_texto=True)
            except Exception as e:  # noqa: BLE001
                res.append({"evento": ev, "prova": nome, "erro": repr(e)[:200]}); continue
            out = Path(f"data/jsonl/uem_{rot}.jsonl"); salvar_jsonl(qs, out)
            res.append({"evento": ev, "prova": nome, **st, "jsonl": str(out), "url": pu, "local": pv["local"],
                        "gab_url": ku, "gab_sha": kv["sha256"], "gab_local": kv["local"], "n_gab": len(gab)})
            tot["n"] += st["n"]; tot["val"] += st["validadas"]
            print(rot, st["lidas"], st["n"], st["validadas"], "gab", len(gab), flush=True)
    json.dump(res, open("data/resumo_uem.json", "w"), indent=1)
    print("TOTAL", dict(tot))

if __name__ == "__main__":
    main()
