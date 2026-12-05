"""Gerador de questões AUTORAIS no padrão de vestibular (ENEM/FUVEST), com verificação independente.

Fluxo por questão:
  1. ESPECIFICAÇÃO   área/disciplina/assunto da taxonomia + habilidade + dificuldade + tipo de contexto
  2. GERAÇÃO         modelo A escreve enunciado ORIGINAL, 5 alternativas, gabarito e resolução (JSON)
  3. RESOLUÇÃO CEGA  modelo B (outro provedor ou outra instância) resolve SEM ver gabarito nem resolução
  4. CHECAGENS       gabarito A == resposta B; 5 alternativas distintas; sem "todas/nenhuma das anteriores";
                     cálculo refeito em Python quando houver números (opcional); originalidade:
                     similaridade com o banco oficial < limite (não pode ser cópia/paráfrase de prova real)
  5. STATUS          passou tudo -> "validada" (ainda sujeita a amostragem humana); falhou -> "revisao_humana"

Regras de conteúdo passadas ao modelo:
  - texto-base próprio (nunca trecho de obra protegida; citações só de domínio público, com fonte)
  - contexto do cotidiano/sociedade/ciência, como no ENEM; uma única alternativa correta
  - distratores plausíveis, baseados em erros conceituais reais, com comprimento parecido
  - dificuldade pelo número de etapas e abstração, não pelo tamanho do texto
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
from dataclasses import dataclass

from ..classify.classificador import CAMINHOS, Provedor
from ..models import Alternativa, Classificacao, Dificuldade, Questao, StatusValidacao, TipoQuestao

SISTEMA_GERADOR = """Você é um elaborador de itens de vestibular brasileiro (padrão ENEM/FUVEST).
Escreva UMA questão ORIGINAL de múltipla escolha. Regras obrigatórias:
- Texto-base próprio. Proibido copiar ou parafrasear questões, textos ou imagens de provas existentes.
  Citações só de obras em domínio público, com a referência.
- Contextualizada (cotidiano, sociedade, ciência, tecnologia, cultura), linguagem do ENEM.
- Exatamente 5 alternativas (A–E), uma única correta, distratores plausíveis baseados em erros comuns,
  todos com tamanho parecido. Proibido "todas as anteriores", "nenhuma das anteriores".
- A dificuldade pedida deve vir do número de etapas, da abstração e do conhecimento prévio — não do tamanho do texto.
- Não dependa de figura. Se precisar de dados, use tabela em texto.
Responda SOMENTE com JSON:
{"texto_apoio": str|null, "enunciado": str, "alternativas": {"A":str,"B":str,"C":str,"D":str,"E":str},
 "gabarito": "A-E", "resolucao": str, "habilidade_enem": "H<n>"|null, "erros_dos_distratores": {"A":str,...}}"""

SISTEMA_RESOLVEDOR = """Resolva a questão de vestibular. Pense passo a passo em silêncio e responda SOMENTE com JSON:
{"resposta": "A-E", "confianca": 0.0-1.0, "ambigua": true|false, "motivo_ambiguidade": str|null}"""


@dataclass
class Especificacao:
    caminho: str              # da taxonomia, ex.: "matematica/matematica/probabilidade_e_combinatoria/probabilidade"
    dificuldade: str          # facil | medio | dificil
    contexto: str = "cotidiano"
    habilidade: str | None = None

    def __post_init__(self):
        if self.caminho not in CAMINHOS:
            raise ValueError(f"caminho fora da taxonomia: {self.caminho}")


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", (t or "").lower()).strip()


def checar_estrutura(d: dict) -> list[str]:
    p = []
    alts = d.get("alternativas") or {}
    if sorted(alts) != list("ABCDE"):
        p.append("alternativas_nao_sao_A_a_E")
    textos = [_norm(v) for v in alts.values()]
    if len(set(textos)) != len(textos):
        p.append("alternativas_repetidas")
    if any(re.search(r"(todas|nenhuma) (as|das) (anteriores|alternativas)", t) for t in textos):
        p.append("alternativa_proibida")
    if d.get("gabarito") not in list("ABCDE"):
        p.append("gabarito_invalido")
    tam = [len(t) for t in textos if t]
    if tam and max(tam) > 3.5 * max(1, min(tam)) and max(tam) > 60:
        p.append("alternativas_com_tamanho_muito_desigual")
    if len(_norm(d.get("enunciado", ""))) < 40:
        p.append("enunciado_curto")
    return p


def originalidade(texto: str, banco_oficial: list[str], limite: float = 0.6) -> float:
    """Maior similaridade com qualquer enunciado oficial (0–1). Acima do limite => reprovada."""
    alvo = _norm(texto)[:600]
    melhor = 0.0
    for t in banco_oficial:
        s = difflib.SequenceMatcher(None, alvo, _norm(t)[:600], autojunk=False).quick_ratio()
        if s > melhor:
            melhor = difflib.SequenceMatcher(None, alvo, _norm(t)[:600], autojunk=False).ratio()
    return melhor


def gerar_uma(spec: Especificacao, gerador: Provedor, resolvedor: Provedor, banco_oficial: list[str],
              registrar_custo=None, numero: int = 1) -> Questao:
    area, disciplina, assunto, *resto = spec.caminho.split("/") + [None]
    pedido = (f"Disciplina: {disciplina}. Assunto: {assunto}. Subassunto: {resto[0] or 'livre'}. "
              f"Dificuldade: {spec.dificuldade}. Contexto: {spec.contexto}. "
              f"Habilidade da Matriz ENEM: {spec.habilidade or 'escolha a mais adequada'}.")
    d, tin, tout = gerador.completar_json(SISTEMA_GERADOR, pedido)
    if registrar_custo:
        registrar_custo(gerador.nome, "geracao", tin, tout)
    alertas = checar_estrutura(d)

    alts = d.get("alternativas") or {}
    prova_txt = (f"{d.get('texto_apoio') or ''}\n{d.get('enunciado','')}\n" +
                 "\n".join(f"{k}) {v}" for k, v in sorted(alts.items())))
    r, tin, tout = resolvedor.completar_json(SISTEMA_RESOLVEDOR, prova_txt)
    if registrar_custo:
        registrar_custo(resolvedor.nome, "verificacao", tin, tout)
    if r.get("resposta") != d.get("gabarito"):
        alertas.append(f"verificador_discorda:{r.get('resposta')}")
    if r.get("ambigua"):
        alertas.append("verificador_aponta_ambiguidade")

    sim = originalidade(prova_txt, banco_oficial)
    if sim >= 0.6:
        alertas.append(f"parecida_com_questao_oficial:{sim:.2f}")

    conteudo = json.dumps(d, ensure_ascii=False, sort_keys=True)
    h = hashlib.sha256(conteudo.encode()).hexdigest()
    q = Questao(
        id=f"FFF-AUT-{h[:10]}", banca="AUTORAL", instituicao="Far From Federal", ano=2026,
        prova="Banco autoral", numero=numero, tipo=TipoQuestao.MULTIPLA_ESCOLHA,
        enunciado=d.get("enunciado", ""), texto_apoio=d.get("texto_apoio"),
        alternativas=[Alternativa(letra=k, texto=v) for k, v in sorted(alts.items()) if k in "ABCDE"],
        gabarito=d.get("gabarito") if d.get("gabarito") in list("ABCDE") else None,
        pagina_origem=1, fonte_pdf=f"autoral:{gerador.nome}", hash_documento=h,
        metodo_extracao=f"geracao:{gerador.nome}+verificacao:{resolvedor.nome}",
        confianca_extracao=1.0 if not alertas else 0.3, alertas=alertas,
        classificacao=Classificacao(area=area, disciplina=disciplina, assunto=assunto, subassunto=resto[0],
                                    habilidades=[f"ENEM:{d['habilidade_enem']}"] if d.get("habilidade_enem") else [],
                                    dificuldade=Dificuldade(spec.dificuldade), confianca=0.9, modelo=gerador.nome),
    )
    q.status_validacao = StatusValidacao.REVISAO_HUMANA if (alertas or q.problemas_estruturais()) else StatusValidacao.VALIDADA
    return q


def plano_de_geracao(por_disciplina: int, mistura=(("facil", 0.3), ("medio", 0.5), ("dificil", 0.2))) -> list[Especificacao]:
    """Distribui N questões por disciplina entre os subassuntos da taxonomia e as dificuldades."""
    folhas = sorted(c for c in CAMINHOS if c.count("/") == 3)
    por_disc: dict[str, list[str]] = {}
    for c in folhas:
        por_disc.setdefault(c.split("/")[1], []).append(c)
    plano = []
    for disc, caminhos in sorted(por_disc.items()):
        for i in range(por_disciplina):
            caminho = caminhos[i % len(caminhos)]
            frac = (i % 10) / 10
            acum, dif = 0.0, "medio"
            for nome, p in mistura:
                acum += p
                if frac < acum:
                    dif = nome
                    break
            plano.append(Especificacao(caminho, dif))
    return plano
