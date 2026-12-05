"""Baixa uma lista de URLs (respeitando robots/intervalo) e mantém o índice data/downloads.json
{url: {local, sha256, paginas, ok}}. Uso: python -m bq.collector.baixar_lista BANCA arquivo_urls.txt"""
import hashlib, json, sys
from pathlib import Path
from .http import ClienteEducado
from .store import validar_pdf

IDX = Path("data/downloads.json")  # substituído por banca abaixo

def baixar(banca, urls, intervalo=1.0):
    IDX = Path(f"data/downloads_{banca}.json")
    idx = json.loads(IDX.read_text()) if IDX.exists() else {}
    c = ClienteEducado(intervalo_min_s=intervalo, timeout=90, tentativas=3)
    for u in urls:
        if u in idx and idx[u].get("ok"):
            continue
        part = Path(f"data/pdfs/{banca}/{hashlib.sha1(u.encode()).hexdigest()}.part")
        try:
            if not c.permitido(u):
                idx[u] = {"ok": False, "erro": "robots"}; continue
            c.baixar(u, part)
            sha = hashlib.sha256(part.read_bytes()).hexdigest()
            dest = part.with_name(sha + ".pdf"); part.replace(dest)
            ok, pags, motivo = validar_pdf(dest)
            idx[u] = {"ok": ok, "local": str(dest), "sha256": sha, "paginas": pags, "motivo": motivo}
        except Exception as e:  # noqa: BLE001
            idx[u] = {"ok": False, "erro": repr(e)[:200]}
        IDX.write_text(json.dumps(idx, indent=0))
    return idx

if __name__ == "__main__":
    banca, arq = sys.argv[1:3]
    urls = [l.strip() for l in open(arq) if l.strip()]
    idx = baixar(banca, urls)
    print(banca, "ok", sum(1 for u in urls if idx.get(u, {}).get("ok")), "de", len(urls))
