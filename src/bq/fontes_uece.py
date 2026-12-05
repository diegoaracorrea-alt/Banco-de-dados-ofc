"""Seleção UECE (CEV) a partir de data/descoberta/uece.json: caderno 'Gabarito 1' de cada prova +
gabarito oficial (definitivo quando publicado, senão preliminar)."""
import json, re, html, unicodedata

def norm(s):
    s = unicodedata.normalize("NFKD", html.unescape(s)).encode("ascii", "ignore").decode().upper()
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", s)).strip()

def selecionar():
    d = json.load(open("data/descoberta/uece.json"))["pdfs"]
    eventos = {}
    for u, x in d.items():
        p = x["pagina"]
        if "vestibular" not in p or "fiscai" in p:
            continue
        if "especial" in p:
            anos = re.findall(r"(20\d\d)", p.split("uece.br/")[1])
            if not anos:
                continue
            m = (int(anos[-1]), "E" + (str(len(re.findall("mombaca|distancia", p))) if False else ""))
            chave = (int(anos[-1]), "E" + re.sub(r"[^a-z]", "", p.split("/")[-2])[:12], p)
        else:
            m = re.search(r"vestibular-?(\d{4})-?\.?(\d)", p)
            if not m:
                continue
            chave = (int(m.group(1)), m.group(2), p)
        eventos.setdefault(chave, []).append((u, norm(x["texto"]), u.split("/")[-1].lower()))
    sel = []
    for (ano, sem, pag), docs in sorted(eventos.items()):
        keys, provas = [], []
        for u, t, n in docs:
            if n.startswith("comunicado") or "isento" in n or "resultado" in t.lower():
                continue
            e_key = bool(re.search(r"gab(of)?(pre|def)|gabarito.?(oficial|definitivo|preliminar)", n)) or "GABARITO OFICIAL" in t
            if e_key:
                f2 = bool(re.search(r"f2|d[12]|dia", n)) or "DIA" in t or "PROVA II" in t or "ESPECIFIC" in t
                dia = "1" if re.search(r"d1|dia.?1", n) or "DIA 1" in t or "1 DIA" in t else ("2" if re.search(r"d2|dia.?2", n) or "DIA 2" in t or "2 DIA" in t else None)
                keys.append({"url": u, "fase": 2 if f2 else 1, "dia": dia, "def": "def" in n or "DEFINITIVO" in t})
                continue
            if re.search(r"g(ab)?0?1\.pdf$", n) or re.search(r"GABARITO 0?1$", t):
                f2 = bool(re.search(r"f2", n)) or "ESPECIFIC" in t
                disc = None
                if f2:
                    mm = re.search(r"ESPECIFICOS?\s+(?:[IV]+\s+)?(.*?)\s+GABARITO", t)
                    disc = mm.group(1) if mm else None
                provas.append({"url": u, "fase": 2 if f2 else 1, "disc": disc})
        for pv in provas:
            cand = [k for k in keys if k["fase"] == pv["fase"]]
            defs = [k for k in cand if k["def"]]
            cand = defs or cand
            if not cand:
                continue
            sel.append({"ano": ano, "sem": sem, "pagina": pag, "prova": pv["url"], "fase": pv["fase"], "disc": pv["disc"],
                        "gabaritos": [k["url"] for k in cand], "definitivo": bool(defs)})
    return sel

if __name__ == "__main__":
    s = selecionar()
    json.dump(s, open("data/selecao_uece.json", "w"), indent=1, ensure_ascii=False)
    import collections
    print(len(s), collections.Counter((x["fase"], x["definitivo"]) for x in s), len({x["pagina"] for x in s}))
    print(collections.Counter(x["disc"] for x in s).most_common(30))
