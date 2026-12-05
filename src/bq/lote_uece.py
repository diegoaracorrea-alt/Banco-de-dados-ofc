"""Extrai as provas da UECE selecionadas (data/selecao_uece.json) com o extrator genérico."""
import json, re, sys, collections
sys.path.insert(0, "src")
from pathlib import Path
from bq.extract.generico import extrair_generico
from bq.answers.gabarito_blocos import ler_gabarito_blocos
from bq.extract.pipeline import salvar_jsonl

IDI = {"ESPANHOL": "espanhol", "INGLES": "ingles", "FRANCES": "frances"}
DISC = {"BIOLOGIA": "biologia", "MATEMATICA": "matematica", "PORTUGUES": "lingua_portuguesa",
        "INGLES": "lingua_estrangeira", "ESPANHOL": "lingua_estrangeira", "FRANCES": "lingua_estrangeira"}

def canon(s):
    s = (s or "").replace("LINGUA ", "")
    for a, b in (("INGLESA", "INGLES"), ("ESPANHOLA", "ESPANHOL"), ("FRANCESA", "FRANCES"), ("PORTUGUESA", "PORTUGUES")):
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()

def gab_f1(blocos):
    v1 = {k: v for k, v in blocos.items() if k[1] == "1"}
    if not v1:
        return {}
    out = {}
    nums = set().union(*[set(v) for v in v1.values()])
    for n in nums:
        vals = {v.get(n, "?") for v in v1.values()}
        if len(vals) == 1 and "?" not in vals:
            out[str(n)] = vals.pop()
        for (sec, _), v in v1.items():
            idi = IDI.get(canon(sec))
            if idi and n in v:
                out[f"{n}:{idi}"] = v[n]
    return out

def main():
    sel = json.load(open("data/selecao_uece.json"))
    idx = json.load(open("data/downloads_UECE.json"))
    res, tot = [], collections.Counter()
    for x in sel:
        p = idx.get(x["prova"], {})
        gs = [(u, idx.get(u, {})) for u in x["gabaritos"]]
        gs = [(u, g) for u, g in gs if g.get("ok")]
        if not p.get("ok") or not gs:
            res.append({**x, "erro": "nao_baixado"}); continue
        gab, ug, hg = None, None, None
        if x["fase"] == 1:
            for u, g in gs:
                gg = gab_f1(ler_gabarito_blocos(g["local"]))
                if gg:
                    gab, ug, hg = gg, u, g["sha256"]; break
        else:
            alvo = canon(x["disc"])
            for u, g in gs:
                for (sec, ver), v in ler_gabarito_blocos(g["local"]).items():
                    if ver == "1" and alvo and (canon(sec) == alvo or (len(alvo) > 5 and (alvo in canon(sec) or canon(sec) in alvo))):
                        gab, ug, hg = {str(k): r for k, r in v.items()}, u, g["sha256"]; break
                if gab: break
            if not gab:  # gabarito por disciplina em arquivo próprio (ex.: gabdeffisquif2.pdf)
                chaves = {"FISICA E QUIMICA": "fisqui", "GEOGRAFIA E HISTORIA": "geohis", "FILOSOFIA E SOCIOLOGIA": "filsoc",
                          "BIOLOGIA": "bio", "MATEMATICA": "mat", "PORTUGUES": "port"}
                ch = chaves.get(alvo)
                for u, g in gs:
                    if ch and ch in u.split("/")[-1].lower():
                        bl = {k: v for k, v in ler_gabarito_blocos(g["local"]).items() if k[1] == "1"}
                        if len(bl) == 1:
                            gab, ug, hg = {str(k): r for k, r in next(iter(bl.values())).items()}, u, g["sha256"]
                            break
        if not gab:
            res.append({**x, "erro": "gabarito_nao_associado"}); tot["sem_gab"] += 1; continue
        rot = f"{x['ano']}{x['sem'][:3]}-f{x['fase']}" + (f"-{canon(x['disc']).lower().replace(' ', '_')}" if x["fase"] == 2 else "")
        disc = DISC.get(canon(x["disc"])) if x["fase"] == 2 else None
        try:
            qs, st = extrair_generico(p["local"], banca="UECE", instituicao="Universidade Estadual do Ceará (CEV/UECE)",
                ano=x["ano"], prova=(f"Vestibular Especial UECE {x['ano']}" if x["sem"].startswith("E") else f"Vestibular UECE {x['ano']}.{x['sem']}") + f" — {x['fase']}ª fase" + (f" — {x['disc'].title()}" if x["disc"] else ""),
                rotulo=rot, url=x["prova"], gab=gab, url_gab=ug, h_gab=hg, dir_midias=Path("data/midias/UECE"), n_alt=4,
                disciplina=disc, versao=f"{rot} (gabarito 1)", alerta_gab=None if x["definitivo"] else "gabarito_preliminar")
        except Exception as e:  # noqa: BLE001
            res.append({**x, "erro": repr(e)[:200]}); continue
        out = Path(f"data/jsonl/uece_{rot}.jsonl"); salvar_jsonl(qs, out)
        res.append({**x, **st, "jsonl": str(out), "local": p["local"], "gab_url": ug, "gab_sha": hg, "gab_local": dict(gs)[ug]["local"]})
        tot["n"] += st["n"]; tot["val"] += st["validadas"]
        print(rot, st["lidas"], st["n"], st["validadas"], "gab", len(gab), flush=True)
    json.dump(res, open("data/resumo_uece.json", "w"), indent=1, ensure_ascii=False)
    print("TOTAL", dict(tot), collections.Counter(r.get("erro") for r in res))

if __name__ == "__main__":
    main()
