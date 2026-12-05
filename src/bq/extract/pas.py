"""Extração do PAS/UnB (Cebraspe): itens Certo/Errado (tipo A), numéricos (B),
múltipla escolha A–D (C) e discursivos (D, ignorados por não terem gabarito objetivo).

Formato das provas: "NN Enunciado..." com recuo deslocado nas linhas seguintes; textos
de apoio sem recuo antes de "julgue os itens". Só a Parte 2 (conhecimentos gerais) é
extraída: na Parte 1 (língua estrangeira) o gabarito não identifica a língua de cada
conjunto e associar por ordem seria adivinhar.
"""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from pathlib import Path

import pymupdf

from ..models import Alternativa, Midia, Questao, StatusValidacao, TipoQuestao
from .layout import ler_documento, recortar_regiao

RE_ITEM = re.compile(r"^(\d{1,3})\s+(\S.*)$")
RE_ITEM_COD = re.compile(r"^([6=>?@A-E]{2,3})\s+(\S.*)$")  # cadernos 2016–2017: dígitos em fonte deslocada
_COD = str.maketrans("6=>?@ABCDE", "0123456789")
RE_TOKEN_ITEM = re.compile(r"^([0-9=>?@A-E]{2,3})\s+(\S.*)$")
RE_ALT = re.compile(r"^([A-D])\s+(\S.*)$")
RE_PARTE2 = re.compile(r"^\s*PARTE\s*(2|II)\b", re.I)
RE_PARTE1 = re.compile(r"^\s*PARTE\s*(1|I)\b(?!I)", re.I)
RE_LIXO = re.compile(r"^(Espaço livre|RASCUNHO|CEBRASPE|CESPE)", re.I)
RE_VISUAL = re.compile(r"\b(figura|gráfico|imagem|esquema|mapa|tabela|ilustra|charge|tirinha|quadro)\b", re.I)


# ---------------------------------------------------------------- gabarito
def ler_gabarito_pas(caminho: str) -> dict:
    """Devolve {'parte2': {num: resp}, 'conjuntos_curtos': n} a partir das linhas Item/Gabarito."""
    doc = pymupdf.open(caminho)
    pares: list[tuple[int, str]] = []
    for page in doc:
        linhas = defaultdict(list)
        for w in page.get_text("words"):
            linhas[round(w[1] / 3)].append((w[0], w[4]))
        chaves = sorted(linhas)
        for i, k in enumerate(chaves):
            ws = sorted(linhas[k])
            if not ws or ws[0][1] != "Item":
                continue
            nums = [(x, t) for x, t in ws[1:]]
            prox = next((sorted(linhas[c]) for c in chaves[i + 1:i + 3]
                         if linhas[c] and sorted(linhas[c])[0][1] == "Gabarito"), None)
            if not prox:
                continue
            resps = prox[1:]
            for x, t in nums:
                if not t.isdigit() or int(t) == 0:
                    continue
                r = min(resps, key=lambda r: abs(r[0] - x), default=None)
                if r and abs(r[0] - x) < 12:
                    pares.append((int(t), r[1]))
    # separa em corridas (reinício da numeração)
    corridas: list[list[tuple[int, str]]] = []
    for n, r in pares:
        if not corridas or n <= corridas[-1][-1][0]:
            corridas.append([])
        corridas[-1].append((n, r))
    longas = [c for c in corridas if len(c) > 10]
    parte2 = dict(longas[0]) if longas else {}
    return {"parte2": parte2, "conjuntos_curtos": len([c for c in corridas if len(c) <= 10]),
            "corridas": [len(c) for c in corridas]}


def classificar_resposta(r: str) -> tuple[TipoQuestao | None, str | None, bool]:
    r = r.strip()
    if r == "X":
        return None, None, True
    if r in ("C", "E"):
        return TipoQuestao.CERTO_ERRADO, r, False
    if r in ("A", "B", "D"):
        return TipoQuestao.MULTIPLA_ESCOLHA, r, False
    if re.fullmatch(r"\d{1,4}", r):
        return TipoQuestao.RESPOSTA_NUMERICA, r, False
    return None, None, False  # TipoD (discursivo) ou desconhecido


# ---------------------------------------------------------------- prova
def _num_item(t: str):
    m = RE_ITEM.match(t)
    if m:
        return int(m.group(1)), m.group(2)
    m = RE_ITEM_COD.match(t)
    if m:
        return int(m.group(1).translate(_COD)), m.group(2)
    return None, None


def _itens(elementos, so_parte2: bool, chaves: set[int] | None = None, minimo: int = 1,
           primeiro: int | None = None):
    """Agrupa elementos em grupos (texto de apoio + itens)."""
    na_parte2 = not so_parte2
    viu_parte = False
    esperado = None
    margens: set[int] = set()
    grupos = []  # cada grupo: {'apoio': [els], 'itens': [item]}
    buf: list = []
    item = None
    for e in elementos:
        t = e.texto.strip() if e.tipo == "texto" else ""
        if e.tipo == "texto":
            if RE_PARTE2.match(t):
                na_parte2, viu_parte = True, True
                buf, item, esperado = [], None, None
                continue
            if RE_PARTE1.match(t):
                na_parte2, viu_parte = False, True
                continue
            if RE_LIXO.match(t) or not t:
                continue
        if not na_parte2:
            continue
        n, resto = _num_item(t) if t else (None, None)
        por_ordem = False
        if (n != esperado and esperado is not None and t and margens
                and any(abs(e.bbox[0] - x) < 3 for x in margens)):
            mt = RE_TOKEN_ITEM.match(t)
            if mt and not re.fullmatch(r"\d+", mt.group(1)):
                n, resto, por_ordem = esperado, mt.group(2), True
        if n is not None and (n == esperado or (esperado is None and n >= minimo and (
                n == primeiro if primeiro else (n in chaves if chaves else n <= 30)))):
            if buf or not grupos:
                grupos.append({"apoio": buf, "itens": []})
                buf = []
            item = {"numero": n, "linhas": [resto], "alts": [], "els": [e], "x": e.bbox[0],
                    "paginas": {e.pagina}, "por_ordem": por_ordem}
            margens.add(round(e.bbox[0]))
            grupos[-1]["itens"].append(item)
            esperado = n + 1
            continue
        if item is not None:
            ma = RE_ALT.match(t) if t else None
            prox_letra = "ABCD"[len(item["alts"])] if len(item["alts"]) < 4 else None
            if ma and ma.group(1) == prox_letra and e.bbox[0] < item["x"] + 30:
                item["alts"].append([ma.group(1), ma.group(2)])
                item["els"].append(e)
                continue
            if e.tipo in ("imagem", "desenho") and e.bbox[0] >= item["x"] + 5 and e.bbox[0] < item["x"] + 200:
                item["els"].append(e)
                item["paginas"].add(e.pagina)
                continue
            mesma_col = abs(e.bbox[0] - item["x"]) < 200
            if e.tipo == "texto" and mesma_col and e.bbox[0] > item["x"] + 8:
                (item["alts"][-1].__setitem__(1, item["alts"][-1][1] + " " + t) if item["alts"]
                 else item["linhas"].append(t))
                item["els"].append(e)
                item["paginas"].add(e.pagina)
                continue
            item = None
        buf.append(e)
    return grupos, viu_parte


def _juntar(linhas: list[str]) -> str:
    s = ""
    for l in linhas:
        l = l.strip()
        if s.endswith("-") and l[:1].islower():
            s = s[:-1] + l
        else:
            s = (s + " " + l).strip()
    return re.sub(r"\s+", " ", s)


def extrair_pas(pdf: str, gab_pdf: str, *, ano: int, etapa: int, periodo: str, url_prova: str,
                url_gab: str, dir_midias: Path) -> tuple[list[Questao], dict]:
    elementos, _diag, doc = ler_documento(pdf)
    gab = ler_gabarito_pas(gab_pdf)
    chaves = set(gab["parte2"])
    minimo = 11 if gab["conjuntos_curtos"] else 1  # itens 1–10 da corrida longa são de uma das línguas
    primeiro = min((k for k in chaves if k >= minimo), default=None)
    melhor = ([], False)
    for so2 in (True, False):            # com/sem cabeçalho "PARTE 2"
        for p in (primeiro, None):       # 1º item exato; senão qualquer número do gabarito
            g, v = _itens(elementos, so2, chaves, minimo, p)
            if sum(len(x["itens"]) for x in g) > sum(len(x["itens"]) for x in melhor[0]):
                melhor = (g, v)
    grupos, viu_parte = melhor
    lidos = [it for g in grupos for it in g["itens"]]
    esperados = [k for k in chaves if k >= minimo]
    ordem_ok = len(lidos) == len(esperados) and lidos and lidos[-1]["numero"] == max(esperados)
    h_doc = hashlib.sha256(Path(pdf).read_bytes()).hexdigest()
    h_gab = hashlib.sha256(Path(gab_pdf).read_bytes()).hexdigest()
    prova_nome = f"PAS/UnB {etapa}ª etapa — subprograma {periodo} (aplicação {ano})"
    qs: list[Questao] = []
    stats = defaultdict(int)
    for gi, g in enumerate(grupos):
        apoio_txt = _juntar([e.texto for e in g["apoio"] if e.tipo == "texto"])
        apoio_midias = [e for e in g["apoio"] if e.tipo in ("imagem", "desenho")]
        rotulo = f"g{gi+1:03d}"
        for it in g["itens"]:
            n = it["numero"]
            if n < minimo:
                stats["parte1_ignorado"] += 1
                continue
            resp = gab["parte2"].get(n)
            if resp is None:
                stats["sem_gabarito"] += 1
                continue
            tipo, gabarito, anulada = classificar_resposta(resp)
            if tipo is None and not anulada:
                stats["discursivo_ignorado"] += 1
                continue
            if anulada:
                tipo = TipoQuestao.MULTIPLA_ESCOLHA if len(it["alts"]) == 4 else TipoQuestao.CERTO_ERRADO
            alertas: list[str] = []
            conf = 0.95
            if it.get("por_ordem"):
                alertas.append("numero_inferido_pela_ordem")
                if not ordem_ok:
                    conf = 0.6
            alts = [Alternativa(letra=l, texto=_juntar([t])) for l, t in it["alts"]]
            if tipo == TipoQuestao.MULTIPLA_ESCOLHA and len(alts) != 4:
                alertas.append(f"alternativas_{len(alts)}_de_4")
                conf = 0.5
            if tipo != TipoQuestao.MULTIPLA_ESCOLHA and alts:
                alertas.append("alternativas_inesperadas")
                conf = min(conf, 0.6)
            enun = _juntar(it["linhas"])
            midias = []
            proprias = [e for e in it["els"] if e.tipo in ("imagem", "desenho")]
            for k, e in enumerate(apoio_midias + proprias):
                try:
                    png = recortar_regiao(doc, e.pagina, e.bbox)
                except Exception:  # noqa: BLE001
                    alertas.append("midia_falhou_recorte")
                    continue
                sha = hashlib.sha256(png).hexdigest()
                cam = dir_midias / f"{sha}.png"
                cam.parent.mkdir(parents=True, exist_ok=True)
                if not cam.exists():
                    cam.write_bytes(png)
                midias.append(Midia(id=f"{rotulo}_{n}_m{k+1}", pagina=e.pagina, bbox=tuple(e.bbox), sha256=sha,
                                    caminho=str(cam), papel="texto_apoio" if e in apoio_midias else "enunciado"))
            if RE_VISUAL.search(enun + " " + apoio_txt[-300:]) and not midias:
                alertas.append("referencia_visual_sem_midia")
                conf = min(conf, 0.8)
            if any(getattr(e, "formula", False) for e in it["els"]):
                alertas.append("formula_reconstruir")
                conf = min(conf, 0.8)
            if len(enun) < 20:
                alertas.append("enunciado_curto")
                conf = min(conf, 0.5)
            if not apoio_txt and not midias:
                alertas.append("sem_texto_de_apoio_detectado")
            q = Questao(
                id=f"UNB-PAS{etapa}-{periodo.replace('/', '_')}-{n:03d}", banca="UNB",
                instituicao="Universidade de Brasília — Cebraspe", ano=ano, prova=prova_nome,
                versao_caderno=periodo, numero=n, tipo=tipo, enunciado=enun,
                texto_apoio=apoio_txt or None, texto_apoio_id=rotulo if apoio_txt else None,
                alternativas=alts, gabarito=gabarito, anulada=anulada, imagens=midias,
                pagina_origem=min(it["paginas"]), paginas=sorted(it["paginas"]),
                fonte_pdf=url_prova, hash_documento=h_doc, fonte_gabarito=url_gab, hash_gabarito=h_gab,
                metodo_extracao="pymupdf_layout_pas", confianca_extracao=conf, alertas=alertas,
            )
            ok = conf >= 0.85 and not q.problemas_estruturais(4)
            q.status_validacao = StatusValidacao.VALIDADA if ok else StatusValidacao.REVISAO_HUMANA
            stats[tipo.value] += 1
            qs.append(q)
    n_gab = len(gab["parte2"])
    resumo = {"itens_lidos": sum(len(g["itens"]) for g in grupos), "itens_gabarito": n_gab,
              "corridas_gabarito": gab["corridas"], "viu_parte": viu_parte, **stats,
              "validadas": sum(q.status_validacao == StatusValidacao.VALIDADA for q in qs)}
    return qs, resumo
