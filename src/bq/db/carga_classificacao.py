"""Grava no PostgreSQL a resolução comentada e a classificação (assunto, dificuldade, habilidades ENEM,
tipo de raciocínio, pré-requisitos) das questões em arquivos .jsonl. Idempotente: substitui a classificação
vigente da mesma origem. Uso: python src/bq/db/carga_classificacao.py arq1.jsonl [arq2.jsonl ...]"""
import json, sys
import psycopg
import yaml

DSN = "postgresql://bq:bq@localhost/bq"


def garantir_assuntos(cur):
    tax = yaml.safe_load(open("src/bq/classify/taxonomia.yaml"))["taxonomia"]
    ids = {}
    def add(caminho, nome, nivel, pai):
        cur.execute("INSERT INTO assunto (pai_id,nivel,nome,caminho) VALUES (%s,%s,%s,%s) ON CONFLICT (caminho) DO NOTHING", (pai, nivel, nome, caminho))
        cur.execute("SELECT id FROM assunto WHERE caminho=%s", (caminho,))
        ids[caminho] = cur.fetchone()[0]
        return ids[caminho]
    for area, discs in tax.items():
        ia = add(area, area, "area", None)
        for disc, assuntos in discs.items():
            idd = add(f"{area}/{disc}", disc, "disciplina", ia)
            for ass, subs in assuntos.items():
                ias = add(f"{area}/{disc}/{ass}", ass, "assunto", idd)
                for sub in subs or []:
                    add(f"{area}/{disc}/{ass}/{sub}", sub, "subassunto", ias)
    return ids


def caminho(c):
    partes = [c.get("area"), c.get("disciplina"), c.get("assunto"), c.get("subassunto")]
    partes = [p for p in partes if p]
    return "/".join(partes) if partes else None


def main(arquivos):
    with psycopg.connect(DSN) as con, con.cursor() as cur:
        ids = garantir_assuntos(cur)
        cur.execute("SELECT codigo FROM habilidade"); habs = {r[0] for r in cur.fetchall()}
        cur.execute("SELECT codigo, id FROM questao"); qid = dict(cur.fetchall())
        n_res = n_cls = 0
        for arq in arquivos:
            res, cls = [], []
            for l in open(arq):
                q = json.loads(l)
                i = qid.get(q["id"])
                if not i:
                    continue
                if q.get("resolucao"):
                    origem = "autoral_manual" if q["id"].startswith("FFF-AUT") else "regra:modelo_gerador"
                    res.append((q["resolucao"], origem, i))
                c = q.get("classificacao") or {}
                cam = caminho(c)
                while cam and cam not in ids:          # sobe na árvore até um nó existente
                    cam = cam.rsplit("/", 1)[0] if "/" in cam else None
                if cam:
                    cls.append((i, ids[cam], c.get("dificuldade"), c.get("tipo_raciocinio") or [], c.get("prerequisitos") or [],
                                c.get("confianca") or 0.5, c.get("modelo") or "regra", [h for h in c.get("habilidades") or [] if h in habs]))
            cur.executemany("UPDATE questao SET resolucao=%s, resolucao_origem=%s WHERE id=%s", res)
            for i, ass, dif, rac, pre, conf, origem, hs in cls:
                cur.execute("UPDATE classificacao SET vigente=false WHERE questao_id=%s AND vigente", (i,))
                cur.execute("""INSERT INTO classificacao (questao_id,assunto_id,dificuldade,tipo_raciocinio,prerequisitos,confianca,origem)
                               VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id""", (i, ass, dif, rac, pre, conf, origem))
                cid = cur.fetchone()[0]
                for h in hs:
                    cur.execute("INSERT INTO classificacao_habilidade VALUES (%s,%s) ON CONFLICT DO NOTHING", (cid, h))
            con.commit()
            n_res += len(res); n_cls += len(cls)
            print(arq, "resoluções", len(res), "classificações", len(cls), flush=True)
        print("TOTAL resoluções", n_res, "classificações", n_cls)


if __name__ == "__main__":
    main(sys.argv[1:])
