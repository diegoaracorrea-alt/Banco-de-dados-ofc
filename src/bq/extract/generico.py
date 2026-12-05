"""Extrator genérico de provas de múltipla escolha (UECE, UFPR, UEM e similares).

Regras:
- Início de questão: "01.", "01 -", "01)", "Questão 01" — aceito só na sequência esperada
  (evita números de linha de poemas, tabelas etc.). Reinício da numeração só é aceito depois de
  um cabeçalho de língua estrangeira (blocos de inglês/espanhol/... com os mesmos números).
- Alternativas: "A)", "(A)", "a)", "A." — também só na ordem A, B, C...
  Com `marcador_resposta`, "►D)" marca a alternativa correta (UFPR publica a prova com o gabarito definitivo).
- Texto entre a última alternativa e a próxima questão vira texto de apoio das questões seguintes.
- Somatória (UEM): alternativas 01, 02, 04, 08, 16, (32, 64).
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from pathlib import Path

from ..models import Alternativa, Classificacao, Midia, Questao, StatusValidacao, TipoQuestao
from .layout import ler_documento, recortar_regiao

RE_Q = re.compile(r"^(?:QUEST[ÃA]O\s*)?0*(\d{1,3})\s*(?:\.(?!\d)|\)|\s[-–]|–|-(?=\s))\s*(.*)$", re.I)
RE_Q_SO = re.compile(r"^(?:QUEST[ÃA]O\s*)0*(\d{1,3})\s*[:.\-–]?\s*(.*)$", re.I)
RE_ALT = re.compile(r"^(►|▶|→)?\s*\(?([A-Ea-e])\s*\)\s*(.*)$|^(►|▶|→)?\s*([A-E])\s*[\.\-–]\s+(.*)$")
RE_SOMA = re.compile(r"^\(?(01|02|04|08|16|32|64)\s*\)?\s*[\)\.\-–]?\s+(\S.*)$")
RE_LIXO = re.compile(r"^(R\s?A\s?S\s?C\s?U\s?N\s?H\s?O|RASCUNHO|P[áa]gina\s*\d+|\d+\s*/\s*\d+|Espaço\s+livre|"
                     r"O número do gabarito deste caderno)", re.I)
RE_VISUAL = re.compile(r"\b(figura|gráfico|imagem|esquema|mapa|charge|tirinha|ilustra|abaixo representad|"
                       r"mostrad[oa] (na|no|a seguir))", re.I)

SECOES = [
    (r"L[ÍI]NGUA PORTUGUESA|PORTUGU[ÊE]S\b|LITERATURA", "lingua_portuguesa"),
    (r"L[ÍI]NGUA (ESTRANGEIRA|INGLESA|ESPANHOLA|FRANCESA|ALEM[ÃA]|ITALIANA|JAPONESA|POLONESA)|INGL[ÊE]S\b|ESPANHOL\b|FRANC[ÊE]S\b",
     "lingua_estrangeira"),
    (r"MATEM[ÁA]TICA", "matematica"), (r"F[ÍI]SICA", "fisica"), (r"QU[ÍI]MICA", "quimica"),
    (r"BIOLOGIA", "biologia"), (r"HIST[ÓO]RIA", "historia"), (r"GEOGRAFIA", "geografia"),
    (r"FILOSOFIA", "filosofia"), (r"SOCIOLOGIA", "sociologia"), (r"ARTES?\b", "artes"),
]
IDIOMAS = {"INGL": "ingles", "ESPANH": "espanhol", "FRANC": "frances", "ALEM": "alemao", "ITALIAN": "italiano",
           "JAPON": "japones", "POLON": "polones"}
AREA = {"matematica": "matematica", "fisica": "ciencias_da_natureza", "quimica": "ciencias_da_natureza",
        "biologia": "ciencias_da_natureza", "historia": "ciencias_humanas", "geografia": "ciencias_humanas",
        "filosofia": "ciencias_humanas", "sociologia": "ciencias_humanas", "lingua_portuguesa": "linguagens",
        "lingua_estrangeira": "linguagens", "artes": "linguagens"}
_MAPA = str.maketrans({"ሺ": "(", "ሻ": ")", "ൌ": "=", "൅": "+", "െ": "−", "ǡ": ",", "Ǥ": ".", "ǣ": ":"})


def normalizar(t: str) -> str:
    t = t.translate(_MAPA)
    t = unicodedata.normalize("NFKC", t)  # 𝒙 → x (alfanuméricos matemáticos)
    return t


def secao_de(t: str) -> tuple[str, str | None] | None:
    s = t.strip()
    if len(s) > 45 or not s or s.upper() != s or re.search(r"\d", s):
        return None
    for pad, disc in SECOES:
        if re.search(pad, s):
            idioma = next((v for k, v in IDIOMAS.items() if k in s), None)
            return disc, idioma
    return None


def _segmentar(elementos, n_alt, somatoria, disciplina):
    itens: list[dict] = []
    atual = None
    esperado = None
    secao, idioma = disciplina, None
    reinicio_ok = False
    lang_inicio = None
    buf: list[str] = []
    apoio = None
    vistos: set[tuple] = set()
    for e in elementos:
        if e.tipo != "texto":
            if atual is not None and not (atual["alts"] and len(atual["alts"]) >= n_alt):
                atual["midias"].append(e)
            continue
        t = normalizar(e.texto.strip())
        if not t or RE_LIXO.match(t):
            continue
        sc = secao_de(t)
        if sc:
            secao = sc[0]
            apoio, buf = None, []
            if sc[1]:
                idioma, reinicio_ok = sc[1], True
            continue
        tq = t.strip("—–_ ") if t.startswith(("—", "–", "_")) else t   # "———— Questão 01 ————" (UEM)
        m = RE_Q_SO.match(tq) if somatoria else (RE_Q.match(tq) or RE_Q_SO.match(tq))
        if m:
            n = int(m.group(1))
            incompletos = all(len(x["alts"]) < 2 for x in itens)
            aceita = (esperado is None or n == esperado
                      or (n == 1 and incompletos)
                      or (reinicio_ok and lang_inicio is not None and n == lang_inicio
                          and (n, idioma) not in vistos))
            # não começa questão nova no meio das alternativas da anterior
            if aceita and atual is not None and 0 < len(atual["alts"]) < (2 if somatoria else n_alt):
                aceita = False
            if aceita and 1 <= n <= 200:
                if buf:
                    txt = re.sub(r"\s+", " ", " ".join(buf)).strip()
                    apoio = txt if len(txt) > 60 else apoio
                    buf = []
                if incompletos and n == 1:
                    itens.clear(); vistos.clear()  # números da capa/instruções: descartados
                atual = {"n": n, "linhas": [m.group(2)] if m.group(2) else [], "alts": [], "marc": [],
                         "midias": [], "els": [e], "paginas": {e.pagina}, "secao": secao,
                         "idioma": idioma if (reinicio_ok or idioma) else None, "apoio": apoio}
                itens.append(atual)
                vistos.add((n, atual["idioma"]))
                if idioma and lang_inicio is None:
                    lang_inicio = n
                esperado = n + 1
                reinicio_ok = False
                continue
        if atual is None:
            buf.append(t)
            continue
        cheio = len(atual["alts"]) >= n_alt and not somatoria
        if somatoria:
            ms = RE_SOMA.match(t)
            ordem = ["01", "02", "04", "08", "16", "32", "64"]
            if ms and ms.group(1) == ordem[len(atual["alts"])] if len(atual["alts"]) < 7 else False:
                atual["alts"].append([ms.group(1), ms.group(2)])
                atual["els"].append(e)
                continue
        else:
            ma = RE_ALT.match(t)
            if ma and not cheio:
                marc = ma.group(1) or ma.group(4)
                letra = (ma.group(2) or ma.group(5)).upper()
                txt = ma.group(3) if ma.group(2) else ma.group(6)
                usadas = {a[0] for a in atual["alts"]}
                # em ordem, ou fora de ordem quando o caderno dispõe as alternativas em grade (A D / B E / C)
                if letra == "ABCDE"[len(atual["alts"])] or (letra in "ABCDE"[:n_alt] and letra not in usadas
                                                           and len(atual["alts"]) >= 1):
                    atual["alts"].append([letra, txt or ""])
                    if marc:
                        atual["marc"].append(letra)
                    atual["els"].append(e)
                    atual["paginas"].add(e.pagina)
                    continue
        if cheio:
            ult = atual["alts"][-1]
            if not buf and not re.search(r"[.?!;)\"”»]\s*$", ult[1]) and len(ult[1]) < 400:
                ult[1] = (ult[1] + " " + t).strip()   # continuação da última alternativa
                continue
            buf.append(t)  # depois da última alternativa: possível texto de apoio da próxima
            continue
        if atual["alts"]:
            atual["alts"][-1][1] = (atual["alts"][-1][1] + " " + t).strip()
        else:
            atual["linhas"].append(t)
        atual["els"].append(e)
        atual["paginas"].add(e.pagina)

    return itens


def extrair_generico(pdf: str, *, banca: str, instituicao: str, ano: int, prova: str, rotulo: str,
                     url: str, gab: dict | None, url_gab: str | None, h_gab: str | None, dir_midias: Path,
                     n_alt: int = 5, marcador_resposta: bool = False, somatoria: bool = False,
                     disciplina: str | None = None, versao: str | None = None, alerta_gab: str | None = None,
                     modo_texto: bool = False) -> tuple[list[Questao], dict]:
    elementos, _d, doc = ler_documento(pdf)
    if modo_texto:  # ordem natural do PDF (útil quando o layout dispõe alternativas em grade)
        from types import SimpleNamespace as NS
        elementos = [NS(tipo="texto", texto=l, pagina=i + 1, bbox=(0, 0, 0, 0), formula=False)
                     for i, pg in enumerate(doc) for l in pg.get_text().split("\n") if l.strip()]
    # a numeração da capa/instruções ("1. Confira...") pode imitar questões: testa cada "1" como início
    inicios = [0] + [i for i, e in enumerate(elementos) if e.tipo == "texto"
                     and (m := (RE_Q.match(normalizar(e.texto.strip()).strip("—–_ "))
                                or RE_Q_SO.match(normalizar(e.texto.strip()).strip("—–_ "))))
                     and int(m.group(1)) == 1][:6]
    melhor = []
    for i0 in inicios:
        its = _segmentar(elementos[max(0, i0 - 4):], n_alt, somatoria, disciplina)
        if sum(len(x["alts"]) >= 2 for x in its) > sum(len(x["alts"]) >= 2 for x in melhor):
            melhor = its
    itens = melhor
    h_doc = hashlib.sha256(Path(pdf).read_bytes()).hexdigest()
    qs: list[Questao] = []
    st = {"lidas": len(itens), "sem_gabarito": 0, "alternativas_incompletas": 0}
    usados = set()
    melhores: dict = {}
    for it in itens:
        k = (it["n"], it["idioma"])
        if k not in melhores or len(it["alts"]) >= len(melhores[k]["alts"]):
            melhores[k] = it
    itens = [it for it in itens if melhores[(it["n"], it["idioma"])] is it]
    for it in itens:
        n, idi = it["n"], it["idioma"]
        qid = f"{banca}-{ano}-{rotulo}-{n:03d}" + (f"-{idi}" if idi else "")
        if qid in usados:
            continue
        usados.add(qid)
        alertas, conf = [], 0.95
        if alerta_gab:
            alertas.append(alerta_gab)
        alts = [Alternativa(letra=l, texto=re.sub(r"\s+", " ", x).strip()) for l, x in sorted(it["alts"])]
        # gabarito
        resp, anulada = None, False
        if marcador_resposta:
            if len(it["marc"]) == 1:
                resp = it["marc"][0]
            elif len(it["marc"]) == 0:
                alertas.append("sem_marcador_de_resposta")
            else:
                alertas.append("varios_marcadores_de_resposta")
        elif gab is not None:
            chave = f"{n}:{idi}" if idi and f"{n}:{idi}" in gab else str(n)
            if idi and f"{n}:{idi}" not in gab:
                chave = None  # questão de língua sem gabarito da língua: não adivinhar
            if chave and chave in gab:
                resp = gab[chave]
                anulada = resp is None
        if resp is None and not anulada:
            st["sem_gabarito"] += 1
        esperado_alts = 2 if somatoria else n_alt
        if len(alts) < esperado_alts:
            st["alternativas_incompletas"] += 1
            continue  # discursiva ou falha de leitura: fora
        if not somatoria and len(alts) != n_alt:
            alertas.append(f"alternativas_{len(alts)}_de_{n_alt}")
            conf = 0.5
        enun = re.sub(r"\s+", " ", " ".join(it["linhas"])).strip().lstrip("—–_ ")
        midias = []
        for k, e in enumerate(it["midias"]):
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
            midias.append(Midia(id=f"{qid}_m{k+1}", pagina=e.pagina, bbox=tuple(e.bbox), sha256=sha, caminho=str(cam)))
        if any(getattr(e, "formula", False) for e in it["els"]):
            alertas.append("formula_reconstruir"); conf = min(conf, 0.75)
        if RE_VISUAL.search(enun) and not midias:
            alertas.append("referencia_visual_sem_midia"); conf = min(conf, 0.7)
        if len(enun) < 15:
            alertas.append("enunciado_curto"); conf = min(conf, 0.5)
        if any(not a.texto for a in alts):
            alertas.append("alternativa_vazia_ou_grafica"); conf = min(conf, 0.6)
        if "�" in enun or re.search(r"[-]", enun + " ".join(a.texto for a in alts)):
            alertas.append("texto_codificacao_quebrada"); conf = min(conf, 0.6)
        tipo = TipoQuestao.SOMATORIA if somatoria else TipoQuestao.MULTIPLA_ESCOLHA
        q = Questao(
            id=qid, banca=banca, instituicao=instituicao, ano=ano, prova=prova, versao_caderno=versao or rotulo,
            numero=n, tipo=tipo, enunciado=enun, texto_apoio=it["apoio"], alternativas=alts, gabarito=resp,
            anulada=anulada, imagens=midias, pagina_origem=min(it["paginas"]), paginas=sorted(it["paginas"]),
            fonte_pdf=url, hash_documento=h_doc, fonte_gabarito=url_gab, hash_gabarito=h_gab,
            metodo_extracao="pymupdf_layout_generico", confianca_extracao=conf, alertas=alertas,
        )
        if it["secao"]:
            q.classificacao = Classificacao(area=AREA[it["secao"]], disciplina=it["secao"], confianca=1.0,
                                            modelo="regra:secao_do_caderno")
        ok = (conf >= 0.85 and (resp is not None or anulada) and not alerta_gab
              and not q.problemas_estruturais(None if somatoria else n_alt))
        q.status_validacao = StatusValidacao.VALIDADA if ok else (
            StatusValidacao.PENDENTE if (resp is None and not anulada) else StatusValidacao.REVISAO_HUMANA)
        if somatoria and q.status_validacao == StatusValidacao.VALIDADA:
            pass
        qs.append(q)
    st["n"] = len(qs)
    st["validadas"] = sum(q.status_validacao == StatusValidacao.VALIDADA for q in qs)
    return qs, st
