"""Extração das provas objetivas do ITA (PDFs gerados em LaTeX).

- Acentos chegam soltos ("Quest˜ao", "´e", "c¸"): recompostos com caracteres combinantes + NFC.
- Questões: "Questão N." (ou "N." na primeira de cada caderno); alternativas "A ( ) ...".
- Gabarito: pares número→letra; quando há cabeçalhos de disciplina lado a lado (2008–2018),
  cada coluna é atribuída à disciplina cujo cabeçalho está mais próximo no eixo x.
- Questões dissertativas (sem alternativas e sem gabarito objetivo) são ignoradas.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from pathlib import Path

import pymupdf

from ..models import Alternativa, Midia, Questao, StatusValidacao, TipoQuestao
from .layout import ler_documento, recortar_regiao

_COMB = {"´": "́", "˜": "̃", "ˆ": "̂", "`": "̀", "¨": "̈", "~": "̃"}
DISCIPLINAS = {"física": "fisica", "fisica": "fisica", "português": "lingua_portuguesa", "inglês": "lingua_estrangeira",
               "matemática": "matematica", "química": "quimica"}
AREA = {"fisica": "ciencias_da_natureza", "quimica": "ciencias_da_natureza", "matematica": "matematica",
        "lingua_portuguesa": "linguagens", "lingua_estrangeira": "linguagens"}

RE_Q = re.compile(r"^Quest[ãa]o\s+(\d{1,2})\s*[.:]?\s*(.*)$", re.I)
RE_QNUM = re.compile(r"^(\d{1,2})\s*\.\s+(\S.*)$")
RE_ALT = re.compile(r"^([A-E])\s*\(\s*\)\s*(.*)$")
RE_VISUAL = re.compile(r"\b(figura|gráfico|esquema|diagrama|circuito|ilustra|mostrad[oa]|tabela)\b", re.I)


def corrigir_acentos(t: str) -> str:
    t = re.sub(r"([cC])¸\s+(?=[´˜ˆ`])", r"\1¸", t)  # "medic¸ ˜ao"
    t = re.sub(r"([´˜ˆ`¨])\s?([A-Za-zı])", lambda m: ("i" if m.group(2) == "ı" else m.group(2)) + _COMB[m.group(1)], t)
    t = re.sub(r"([cC])\s?¸|¸\s?([cC])", lambda m: (m.group(1) or m.group(2)) + "̧", t)
    t = t.replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")
    return unicodedata.normalize("NFC", t)


def ler_gabarito_ita(caminho: str) -> dict:
    """{(disciplina|None, numero): resposta | None(anulada)}"""
    doc = pymupdf.open(caminho)
    ws = doc[0].get_text("words")
    por_y: dict[int, list] = {}
    for w in ws:
        if w[4].lower() in DISCIPLINAS:
            por_y.setdefault(round(w[1]), []).append((w[0], DISCIPLINAS[w[4].lower()]))
    cab = max(por_y.values(), key=len) if por_y else []
    lado_a_lado = len(cab) >= 2
    out: dict = {}
    pares = []
    for w in ws:
        if not w[4].isdigit():
            continue
        viz = [v for v in ws if 0 < v[0] - w[2] < 80 and abs(v[1] - w[1]) < 6]
        if not viz:
            continue
        r = min(viz, key=lambda v: v[0])[4].strip()
        if r in ("(*)", "*", "X") or r.lower().startswith("anulad"):
            r = None
        elif not re.fullmatch(r"[A-E]", r):
            continue
        disc = min(cab, key=lambda c: abs(c[0] - w[0]))[1] if lado_a_lado else None
        pares.append((disc, int(w[4]), r))
    nums = [n for _, n, _ in pares]
    unicos = len(nums) == len(set(nums))
    for d, n, r in pares:
        out[(d, n)] = r
        if unicos:
            out[(None, n)] = r  # numeração contínua (caderno único da 1ª fase)
    return out


def extrair_ita(pdf: str, gab: dict, *, ano: int, disciplina: str | None, url: str, url_gab: str,
                h_gab: str, dir_midias: Path, rotulo: str) -> tuple[list[Questao], dict]:
    elementos, _d, doc = ler_documento(pdf)
    itens, atual, esperado, secao = [], None, None, disciplina
    for e in elementos:
        if e.tipo != "texto":
            if atual is not None:
                atual["midias"].append(e)
            continue
        t = corrigir_acentos(e.texto.strip())
        if not t:
            continue
        if t.lower() in DISCIPLINAS and len(t) < 12:
            secao = DISCIPLINAS[t.lower()]
            continue
        m = RE_Q.match(t)
        n = int(m.group(1)) if m else None
        if not m:
            mq = RE_QNUM.match(t)
            if mq and (esperado is None or int(mq.group(1)) == esperado) and (atual is None or atual["alts"]):
                m, n = mq, int(mq.group(1))
        if m and (esperado is None or n == esperado or (atual is None)):
            atual = {"n": n, "linhas": [m.group(2)] if m.group(2) else [], "alts": [], "midias": [], "els": [e],
                     "paginas": {e.pagina}, "secao": secao}
            itens.append(atual)
            esperado = n + 1
            continue
        if atual is None:
            continue
        ma = RE_ALT.match(t)
        prox = "ABCDE"[len(atual["alts"])] if len(atual["alts"]) < 5 else None
        if ma and ma.group(1) == prox:
            atual["alts"].append([ma.group(1), ma.group(2)])
        elif atual["alts"] and len(atual["alts"]) < 5:
            atual["alts"][-1][1] += " " + t
        elif atual["alts"]:
            continue  # texto após a alternativa E (rodapé, instruções)
        else:
            atual["linhas"].append(t)
        atual["els"].append(e)
        atual["paginas"].add(e.pagina)

    h_doc = hashlib.sha256(Path(pdf).read_bytes()).hexdigest()
    qs, st = [], {"lidas": len(itens), "sem_alternativas": 0, "sem_gabarito": 0}
    for it in itens:
        if len(it["alts"]) == 0:
            st["sem_alternativas"] += 1
            continue
        chave = (disciplina, it["n"])
        if chave not in gab:
            st["sem_gabarito"] += 1
            continue
        resp = gab[chave]
        alertas, conf = [], 0.95
        alts = [Alternativa(letra=l, texto=re.sub(r"\s+", " ", x).strip()) for l, x in it["alts"]]
        enun = re.sub(r"\s+", " ", " ".join(it["linhas"])).strip()
        if len(alts) != 5:
            alertas.append(f"alternativas_{len(alts)}_de_5"); conf = 0.5
        if any(getattr(e, "formula", False) for e in it["els"]) or re.search(r"(^|\s)p\s*$|√\s*$", enun):
            alertas.append("formula_reconstruir"); conf = min(conf, 0.75)
        midias = []
        for k, e in enumerate(it["midias"]):
            try:
                png = recortar_regiao(doc, e.pagina, e.bbox)
            except Exception:  # noqa: BLE001
                alertas.append("midia_falhou_recorte"); continue
            sha = hashlib.sha256(png).hexdigest()
            cam = dir_midias / f"{sha}.png"
            cam.parent.mkdir(parents=True, exist_ok=True)
            if not cam.exists():
                cam.write_bytes(png)
            midias.append(Midia(id=f"{rotulo}_{it['n']}_m{k+1}", pagina=e.pagina, bbox=tuple(e.bbox), sha256=sha,
                                caminho=str(cam)))
        if RE_VISUAL.search(enun) and not midias:
            alertas.append("referencia_visual_sem_midia"); conf = min(conf, 0.7)
        if any(len(a.texto) == 0 for a in alts):
            alertas.append("alternativa_vazia_ou_grafica"); conf = min(conf, 0.6)
        if "�" in enun or re.search(r"[´˜ˆ¸]", enun):
            alertas.append("texto_codificacao_quebrada"); conf = min(conf, 0.6)
        q = Questao(
            id=f"ITA-{ano}-{rotulo}-{it['n']:02d}", banca="ITA", instituicao="Instituto Tecnológico de Aeronáutica",
            ano=ano, prova=f"ITA {ano} — 1ª fase" + (f" — {disciplina}" if disciplina else ""), versao_caderno=rotulo,
            numero=it["n"], tipo=TipoQuestao.MULTIPLA_ESCOLHA, enunciado=enun, alternativas=alts,
            gabarito=resp, anulada=resp is None, imagens=midias, pagina_origem=min(it["paginas"]),
            paginas=sorted(it["paginas"]), fonte_pdf=url, hash_documento=h_doc, fonte_gabarito=url_gab,
            hash_gabarito=h_gab, metodo_extracao="pymupdf_layout_ita", confianca_extracao=conf, alertas=alertas,
        )
        disc = it["secao"]
        if disc:
            from ..models import Classificacao
            q.classificacao = Classificacao(area=AREA[disc], disciplina=disc, confianca=1.0,
                                            modelo="regra:secao_do_caderno")
        ok = conf >= 0.85 and not q.problemas_estruturais()
        q.status_validacao = StatusValidacao.VALIDADA if ok else StatusValidacao.REVISAO_HUMANA
        qs.append(q)
    st["n"] = len(qs)
    st["validadas"] = sum(q.status_validacao == StatusValidacao.VALIDADA for q in qs)
    return qs, st
