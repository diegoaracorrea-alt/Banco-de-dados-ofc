"""Rastreador educado para descobrir PDFs de provas/gabaritos em sites oficiais.

Só segue links dentro dos hosts permitidos, respeita robots.txt (via ClienteEducado),
limita páginas e profundidade e só entra em links cujo texto/URL sugira vestibular.
Uso: python -m bq.collector.rastreador <id> <host1,host2> <seed1> [seed2 ...]
"""
from __future__ import annotations

import json
import re
import sys
from collections import deque
from pathlib import Path
from urllib.parse import urljoin, urldefrag, urlparse

from .http import BloqueadoPorRobots, ClienteEducado

SEGUIR = re.compile(r"vestib|prova|anterior|gabarit|process|seletiv|\bps\d|ps20|pss|ssa|caderno|edi[cç][aã]o|"
                    r"concurso|arquivo|resultado|20[012]\d|19\d\d|fase|ingresso|selec", re.I)
EVITAR = re.compile(r"\.(jpg|jpeg|png|gif|zip|rar|docx?|xlsx?|mp4|mp3|css|js)(\?|$)|login|logout|wp-admin|"
                    r"facebook|instagram|twitter|whatsapp|mailto:|javascript:|#", re.I)
RE_HREF = re.compile(r"""<a\b[^>]*?href\s*=\s*["']([^"']+)["'][^>]*>(.*?)</a>""", re.I | re.S)


def rastrear(hosts: set[str], seeds: list[str], max_paginas: int = 400, max_prof: int = 5,
             intervalo: float = 1.0) -> dict:
    c = ClienteEducado(intervalo_min_s=intervalo, timeout=30, tentativas=2)
    vistos, pdfs, erros = set(), {}, []
    fila = deque((s, 0) for s in seeds)
    paginas = 0
    while fila and paginas < max_paginas:
        url, prof = fila.popleft()
        url = urldefrag(url)[0]
        if url in vistos:
            continue
        vistos.add(url)
        try:
            html = c.get_html(url)
        except BloqueadoPorRobots:
            erros.append([url, "robots"])
            continue
        except Exception as e:  # noqa: BLE001
            erros.append([url, repr(e)[:120]])
            continue
        paginas += 1
        for href, texto in RE_HREF.findall(html):
            texto = re.sub(r"<[^>]+>|\s+", " ", texto).strip()
            alvo = urldefrag(urljoin(url, href.strip()))[0]
            p = urlparse(alvo)
            if p.scheme not in ("http", "https") or p.hostname not in hosts:
                continue
            if re.search(r"\.pdf(\?|$)", alvo, re.I):
                pdfs.setdefault(alvo, {"texto": texto, "pagina": url})
                continue
            if EVITAR.search(alvo) or prof + 1 > max_prof or alvo in vistos:
                continue
            if SEGUIR.search(alvo) or SEGUIR.search(texto):
                fila.append((alvo, prof + 1))
    return {"paginas": paginas, "pdfs": pdfs, "erros": erros[:50], "fila_restante": len(fila)}


if __name__ == "__main__":
    ident, hosts, *seeds = sys.argv[1:]
    r = rastrear(set(hosts.split(",")), seeds)
    Path("data/descoberta").mkdir(parents=True, exist_ok=True)
    Path(f"data/descoberta/{ident}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(ident, "paginas", r["paginas"], "pdfs", len(r["pdfs"]), "erros", len(r["erros"]), "fila", r["fila_restante"])
