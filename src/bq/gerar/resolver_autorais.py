"""Gera resoluções + classificação ampliada para as questões autorais (custo zero).

- Múltipla escolha (geradas_templates.jsonl): resolvedor por modelo (resolucoes.py).
- Certo/Errado (geradas_certo_errado.jsonl): reconstrói a questão-base de cada item (mesma semente 2027 usada
  na geração) e explica por que a afirmação está certa ou errada.
Saída: reescreve os .jsonl com os campos `resolucao` e `classificacao` (habilidades/competências ENEM,
tipo de raciocínio, pré-requisitos).
"""
import hashlib, json, random, re, sys
sys.path.insert(0, "src")
from bq.gerar import templates as T
from bq.gerar.resolucoes import resolver
from bq.gerar.classificacao_autoral import enriquecer

def reconstruir_ce():
    exist = {json.loads(l)["hash_documento"] for l in open("data/autorais/geradas_templates.jsonl")}
    qs = T.produzir(6000, semente=2027, max_tentativas=600000, max_por_modelo=2600)
    novos = [q for q in qs if q["chave"] not in exist]
    rnd = random.Random(77); mapa = {}; vistos = set()
    for q in novos:
        certo = rnd.random() < 0.5
        gi = "ABCDE".index(q["gabarito"])
        alt = q["alternativas"][gi] if certo else q["alternativas"][rnd.choice([i for i in range(5) if i != gi])]
        k = hashlib.sha1((q["chave"] + "|" + alt).encode()).hexdigest()
        if k in vistos:
            continue
        vistos.add(k)
        mapa[f"FFF-CE-{k[:12]}"] = (q, alt, certo)
    return mapa

def main():
    stats = {"mc_ok": 0, "mc_sem": 0, "ce_ok": 0, "ce_sem": 0}
    linhas = []
    for l in open("data/autorais/geradas_templates.jsonl"):
        q = json.loads(l); m = q["metodo_extracao"].split(":")[1]
        alts = [a["texto"] for a in q["alternativas"]]
        r = resolver(m, q["enunciado"], alts, q["gabarito"])
        q["resolucao"] = r
        stats["mc_ok" if r else "mc_sem"] += 1
        q["classificacao"] = enriquecer(q["classificacao"], m)
        linhas.append(json.dumps(q, ensure_ascii=False))
    open("data/autorais/geradas_templates.jsonl", "w").write("\n".join(linhas) + "\n")

    mapa = reconstruir_ce(); linhas = []
    for l in open("data/autorais/geradas_certo_errado.jsonl"):
        q = json.loads(l); m = q["metodo_extracao"].split(":")[1]
        base = mapa.get(q["id"])
        r = None
        if base:
            b, alt, certo = base
            if ("C" if certo else "E") == q["gabarito"]:
                rb = resolver(m, b["enunciado"], b["alternativas"], b["gabarito"])
                if rb:
                    corpo = re.sub(r" da alternativa \([A-E]\)", "", rb.split("\n\nResposta:")[0])
                    certa = b["alternativas"]["ABCDE".index(b["gabarito"])]
                    r = corpo + f"\n\nA resposta correta da situação é: {certa}."
                    if certo:
                        r += f"\nO item afirma exatamente isso («{alt}»). Item CERTO."
                    else:
                        r += f"\nO item afirma «{alt}», que não é o resultado correto. Item ERRADO."
                        L = "ABCDE"[b["alternativas"].index(alt)]
                        motivo = [x for x in rb.split("\n") if x.startswith(f"• ({L})")]
                        if motivo:
                            r += "\nOnde está o erro: " + motivo[0].split(") ", 1)[1]
        q["resolucao"] = r
        stats["ce_ok" if r else "ce_sem"] += 1
        q["classificacao"] = enriquecer(q["classificacao"], m)
        linhas.append(json.dumps(q, ensure_ascii=False))
    open("data/autorais/geradas_certo_errado.jsonl", "w").write("\n".join(linhas) + "\n")
    print(stats)

if __name__ == "__main__":
    main()
