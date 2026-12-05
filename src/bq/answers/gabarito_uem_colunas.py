"""Gabarito definitivo da UEM em colunas (uma por disciplina): cada tripla
(questão, soma, alternativas) é atribuída ao cabeçalho de disciplina mais próximo acima dela.
"*" (resposta alterada) é aceito; "Anulada" vira None."""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict

import pymupdf

CAB = ["CONHECIMENTOS GERAIS", "LINGUA PORTUGUESA", "LITERATURA", "ESPANHOL", "FRANCES", "INGLES", "ARTE",
       "BIOLOGIA", "EDUCACAO FISICA", "FILOSOFIA", "FISICA", "GEOGRAFIA", "HISTORIA", "MATEMATICA", "QUIMICA",
       "SOCIOLOGIA"]


def _n(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()).strip()


def ler(caminho: str) -> dict[str, dict[str, str | None]]:
    out: dict = defaultdict(dict)
    for page in pymupdf.open(caminho):
        cabs, palavras = [], []
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = _n("".join(s["text"] for s in l["spans"]))
                x0, y0, x1, y1 = l["bbox"]
                t2 = re.sub(r"^PROVA \d\s*[–-]\s*", "", t)
                if t2 in CAB:
                    cabs.append(((x0 + x1) / 2, y0, t2))
        for w in page.get_text("words"):
            palavras.append((w[0], w[1], w[2], w[4]))
        linhas = defaultdict(list)
        for x0, y0, x1, t in palavras:
            linhas[round(y0 / 4)].append((x0, x1, t, y0))
        for ws in linhas.values():
            ws.sort()
            i = 0
            while i < len(ws) - 1:
                x0, _, t, y = ws[i]
                if re.fullmatch(r"\d{2}", t):
                    r = ws[i + 1][2]
                    if re.fullmatch(r"\d{2}\*?", r) or r.lower().startswith("anulad"):
                        fim = ws[i + 2][1] if i + 2 < len(ws) and re.fullmatch(r"[\d\-]+", ws[i + 2][2]) else ws[i + 1][1]
                        cx = (x0 + fim) / 2
                        acima = [c for c in cabs if c[1] < y]
                        if acima:
                            ymax = max(c[1] for c in acima)
                            # cabeçalhos da mesma faixa (mais próxima acima), escolhe o mais perto no eixo x
                            faixa = [c for c in acima if c[1] > ymax - 40]
                            cab = min(faixa, key=lambda c: abs(c[0] - cx))[2]
                            resp = None if r.lower().startswith("anulad") else r.rstrip("*")
                            n = str(int(t))
                            if n in out[cab] and out[cab][n] != resp:
                                out[cab][n] = "CONFLITO"
                            else:
                                out[cab][n] = resp
                        i += 3 if fim != ws[i + 1][1] else 2
                        continue
                i += 1
    return {k: {n: r for n, r in v.items() if r != "CONFLITO"} for k, v in out.items()}
