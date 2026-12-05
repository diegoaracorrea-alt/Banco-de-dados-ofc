"""Gabaritos em blocos "números… letras…" separados por seções (disciplina/língua) e versões
("GABARITO 1"), como os da UECE. Devolve {(secao_normalizada, versao): {numero: letra|None}}."""
from __future__ import annotations

import re
import unicodedata

import pymupdf


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z ]", " ", re.sub(r"\s+", " ", s)).strip()


def ler_gabarito_blocos(caminho: str) -> dict:
    out: dict = {}
    secao, versao = "", "1"
    pend: list[int] = []
    RESP = re.compile(r"^([A-E]|X|\*|NULA|ANULADA|-)$", re.I)
    for page in pymupdf.open(caminho):
        for linha in page.get_text().split("\n"):
            t = linha.strip()
            if not t:
                continue
            m = re.fullmatch(r"GABARITO\s*(\d)", t, re.I)
            if m:
                versao, pend = m.group(1), []
                continue
            toks = t.split()
            if all(re.fullmatch(r"\d{1,3}", x) or RESP.match(x) for x in toks):
                for x in toks:
                    if re.fullmatch(r"\d{1,3}", x):
                        pend.append(int(x))
                    elif pend:
                        n = pend.pop(0)
                        r = x.upper()
                        out.setdefault((secao, versao), {})[n] = r if re.fullmatch(r"[A-E]", r) else None
                continue
            if t.upper() == t and len(t) < 70 and not re.search(r"\d", t) and len(_norm(t)) > 3:
                secao, pend = _norm(t), []
    return out
