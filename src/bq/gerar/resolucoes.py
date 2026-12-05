"""Resoluções comentadas das questões autorais geradas por modelo (custo zero).

Cada resolvedor relê os dados do próprio enunciado (números, itens das tabelas de fatos), refaz a conta
passo a passo e explica por que as demais alternativas estão erradas sempre que o erro é identificável.
Garantia: `resolver()` só devolve texto se a resposta recalculada coincidir com a alternativa do gabarito;
caso contrário devolve None (a questão fica sinalizada, nunca com uma resolução que contradiga o gabarito).
"""
from __future__ import annotations

import math
import re
from collections import Counter
from fractions import Fraction

from . import templates as T
from . import templates2 as T2

br, brl = T.br, T.brl
R: dict = {}


def resolvedor(*nomes):
    def deco(f):
        for n in nomes:
            R[n] = f
        return f
    return deco


# ---------------------------------------------------------------- utilidades
def nb(s: str) -> float:
    """Número em formato brasileiro ('1 200,50', '−3') → float."""
    s = s.strip().replace("−", "-").replace(" ", "")
    return float(s.replace(".", "").replace(",", ".")) if "," in s else float(s)


NUM = r"[-−]?\d{1,3}(?:\s\d{3})*(?:,\d+)?|[-−]?\d+(?:,\d+)?"


def nums(texto: str) -> list[float]:
    return [nb(x) for x in re.findall(NUM, texto)]


def letra_de(alts, valor_txt):
    for i, a in enumerate(alts):
        if a == valor_txt:
            return "ABCDE"[i]
    return None


def erros(alts, gab, candidatos):
    """candidatos: [(texto_formatado, explicação)] → linhas para os distratores que aparecem nas alternativas."""
    out, vistos = [], set()
    for txt, expl in candidatos:
        l = letra_de(alts, txt)
        if l and l != gab and l not in vistos:
            vistos.add(l)
            out.append(f"• ({l}) {txt}: {expl}")
    return out


def montar_texto(passos, alts, gab, distratores=()):
    t = "Resolução:\n" + "\n".join(passos)
    t += f"\n\nResposta: alternativa ({gab}) — {alts['ABCDE'.index(gab)]}."
    if distratores:
        t += "\n\nPor que as outras estão erradas:\n" + "\n".join(distratores)
    return t


def confere(alts, gab, texto_correto):
    return alts["ABCDE".index(gab)] == texto_correto


# ======================================================================= MATEMÁTICA
@resolvedor("m_desconto")
def _(e, a, g):
    p, d = nums(e.split("custava")[1])[0], nums(e.split("desconto de")[1])[0]
    c = p * (1 - d / 100)
    if not confere(a, g, brl(c)):
        return None
    return montar_texto([
        f"1) O desconto é de {br(d)}% sobre {brl(p)}: {br(d)}% × {brl(p)} = {brl(p * d / 100)}.",
        f"2) Valor pago = preço − desconto = {brl(p)} − {brl(p * d / 100)} = {brl(c)}.",
        f"Atalho: pagar com {br(d)}% de desconto é pagar {br(100 - d)}% do preço: {br((100 - d) / 100, 2)} × {brl(p)} = {brl(c)}."],
        a, g, erros(a, g, [(brl(p * d / 100), "é só o valor do desconto, não o valor pago."),
                           (brl(p - d), "subtraiu o número da porcentagem como se fosse reais."),
                           (brl(p * (1 + d / 100)), "aplicou um aumento em vez de desconto.")]))


@resolvedor("m_aumentos_sucessivos")
def _(e, a, g):
    x, y = [int(v) for v in re.findall(r"de (\d+)%", e)[:2]]
    tot = round(((1 + x / 100) * (1 + y / 100) - 1) * 100, 2)
    if not confere(a, g, f"{br(tot)}%"):
        return None
    return montar_texto([
        f"1) Cada reajuste multiplica o preço: +{x}% → fator {br(1 + x / 100, 2)}; +{y}% → fator {br(1 + y / 100, 2)}.",
        f"2) Fator acumulado = {br(1 + x / 100, 2)} × {br(1 + y / 100, 2)} = {br((1 + x / 100) * (1 + y / 100), 4)}.",
        f"3) Aumento total = ({br((1 + x / 100) * (1 + y / 100), 4)} − 1) × 100% = {br(tot)}%.",
        "Atenção: porcentagens sucessivas não se somam, porque o 2º reajuste incide sobre o preço já reajustado."],
        a, g, erros(a, g, [(f"{br(x + y)}%", "somou as porcentagens, ignorando que o 2º aumento incide sobre o valor já aumentado.")]))


@resolvedor("m_juros_simples")
def _(e, a, g):
    c = nums(e.split("aplicou")[1])[0]; i = nums(e.split("simples de")[1])[0]; t = nums(e.split("durante")[1])[0]
    j = c * i / 100 * t
    if not confere(a, g, brl(j)):
        return None
    return montar_texto([
        "Nos juros simples, J = C · i · t (com i em forma decimal e na mesma unidade de tempo de t).",
        f"C = {brl(c)}, i = {br(i, 1)}% ao mês = {br(i / 100, 3)}, t = {br(t)} meses.",
        f"J = {brl(c)} × {br(i / 100, 3)} × {br(t)} = {brl(j)}."],
        a, g, erros(a, g, [(brl(c * i / 100), "é o juro de apenas 1 mês."), (brl(j + c), "é o montante (capital + juros), não os juros."),
                           (brl(c * ((1 + i / 100) ** t - 1)), "calculou juros compostos.")]))


@resolvedor("m_regra_de_tres")
def _(e, a, g):
    p, h1, h2 = nums(e)[0], nums(e)[1], nums(e.split("em ")[-1])[0]
    res = p / h1 * h2
    if not confere(a, g, br(res)):
        return None
    return montar_texto([
        f"Grandezas diretamente proporcionais (mais horas → mais peças).",
        f"1) Ritmo: {br(p)} ÷ {br(h1)} = {br(p / h1)} peças por hora.",
        f"2) Em {br(h2)} horas: {br(p / h1)} × {br(h2)} = {br(res)} peças.",
        f"(Regra de três: {br(p)}/{br(h1)} = x/{br(h2)} ⇒ x = {br(res)}.)"], a, g,
        erros(a, g, [(br(p * h1 // h2 if h2 else 0), "montou a proporção invertida."), (br(p * h2), "multiplicou o total pelas horas, sem dividir pelas horas iniciais.")]))


@resolvedor("m_regra_de_tres_inversa")
def _(e, a, g):
    t, d, t2 = nums(e)[0], nums(e)[1], nums(e.split("Mantido")[1])[0]
    res = t * d / t2
    if not confere(a, g, f"{br(res)} dias"):
        return None
    return montar_texto([
        "Grandezas inversamente proporcionais: mais pedreiros → menos dias. O produto (pedreiros × dias) é constante.",
        f"1) Trabalho total = {br(t)} × {br(d)} = {br(t * d)} pedreiros·dia.",
        f"2) Com {br(t2)} pedreiros: {br(t * d)} ÷ {br(t2)} = {br(res)} dias."], a, g,
        erros(a, g, [(f"{br(d * t2 / t, 1)} dias", "tratou as grandezas como diretamente proporcionais.")]))


@resolvedor("m_media")
def _(e, a, g):
    ns = [int(x) for x in re.findall(r"\d+", e.split("notas")[1])]
    m = sum(ns) / len(ns)
    if not confere(a, g, br(m)):
        return None
    return montar_texto([
        "Média aritmética = soma dos valores ÷ quantidade de valores.",
        f"Soma = {' + '.join(map(str, ns))} = {sum(ns)}.",
        f"Média = {sum(ns)} ÷ {len(ns)} = {br(m)}."], a, g,
        erros(a, g, [(br(max(ns)), "é a maior nota, não a média."), (br(min(ns)), "é a menor nota."), (br(sum(ns)), "é a soma, faltou dividir pela quantidade.")]))


@resolvedor("m_mediana")
def _(e, a, g):
    xs = [int(x) for x in re.findall(r"\d+", e.split("foram:")[1])]
    s = sorted(xs); med = s[len(s) // 2]
    if not confere(a, g, f"{med} min"):
        return None
    return montar_texto([
        "A mediana é o valor central dos dados em ordem crescente.",
        f"Em ordem: {', '.join(map(str, s))}.",
        f"São {len(s)} valores (quantidade ímpar): o central é o {len(s) // 2 + 1}º, que vale {med} min."], a, g,
        erros(a, g, [(f"{xs[len(xs) // 2]} min", "pegou o valor do meio sem ordenar os dados."),
                     (f"{round(sum(xs) / len(xs))} min", "é (aproximadamente) a média, não a mediana.")]))


@resolvedor("m_funcao_afim")
def _(e, a, g):
    fixo = nums(e.split("R$")[1])[0]; var = nums(e.split("mais R$")[1])[0]; x = nums(e.split("Quem consumir")[1])[0]
    v = fixo + var * x
    if not confere(a, g, brl(v)):
        return None
    return montar_texto([
        "O valor total é uma função afim: V(x) = parte fixa + (valor por unidade) · x.",
        f"V(x) = {br(fixo)} + {br(var, 2)}x.",
        f"Para x = {br(x)}: V = {br(fixo)} + {br(var, 2)} × {br(x)} = {br(fixo)} + {br(var * x, 2)} = {brl(v)}."], a, g,
        erros(a, g, [(brl(var * x), "esqueceu a parte fixa."), (brl(fixo * x), "multiplicou a taxa fixa pela quantidade."),
                     (brl((fixo + var) * x), "cobrou a taxa fixa em cada unidade.")]))


@resolvedor("m_equacao")
def _(e, a, g):
    m = re.search(r"(\d+)x ([+−]) (\d+) = (-?\d+)", e)
    k, s, b, c = int(m.group(1)), m.group(2), int(m.group(3)), int(m.group(4))
    b = b if s == "+" else -b
    x = (c - b) / k
    if not confere(a, g, br(x)):
        return None
    op = f"subtraímos {b}" if b >= 0 else f"somamos {-b}"
    return montar_texto([
        f"{k}x {s} {abs(b)} = {c}",
        f"1) Isolando o termo com x ({op} dos dois lados): {k}x = {c} {'−' if b >= 0 else '+'} {abs(b)} = {c - b}.",
        f"2) Dividindo por {k}: x = {c - b} ÷ {k} = {br(x)}.",
        f"Verificação: {k} · {br(x)} {s} {abs(b)} = {c}. ✔"], a, g,
        erros(a, g, [(br((c + b) / k), "trocou o sinal ao passar o termo independente para o outro lado.")]))


@resolvedor("m_area_custo")
def _(e, a, g):
    x, y = [int(v) for v in re.findall(r"(\d+) m", e)[:2]]; p = nums(e.split("R$")[1])[0]
    if not confere(a, g, brl(x * y * p)):
        return None
    return montar_texto([
        f"1) Área do retângulo = comprimento × largura = {x} × {y} = {x * y} m².",
        f"2) Custo = área × preço por m² = {x * y} × {brl(p)} = {brl(x * y * p)}."], a, g,
        erros(a, g, [(brl(2 * (x + y) * p), "usou o perímetro em vez da área."), (brl(x * y * p // 2), "calculou metade da área.")]))


@resolvedor("m_volume")
def _(e, a, g):
    c, l = [int(v) for v in re.findall(r"(\d+) m de", e)[:2]]; h = nums(e.split("largura e")[1])[0]
    v = c * l * h * 1000
    if not confere(a, g, f"{br(v)} litros"):
        return None
    return montar_texto([
        f"1) Volume do bloco retangular = comprimento × largura × profundidade = {c} × {l} × {br(h, 1)} = {br(c * l * h, 2)} m³.",
        f"2) Como 1 m³ = 1 000 L: {br(c * l * h, 2)} × 1 000 = {br(v)} litros."], a, g,
        erros(a, g, [(f"{br(c * l * h)} litros", "esqueceu de converter m³ em litros (×1 000)."),
                     (f"{br(2 * (c * l + c * h + l * h) * 1000)} litros", "calculou a área da superfície, não o volume.")]))


@resolvedor("m_pitagoras")
def _(e, a, g):
    x, y = [int(v) for v in re.findall(r"(\d+) dm", e)[:2]]; c = math.isqrt(x * x + y * y)
    if c * c != x * x + y * y or not confere(a, g, f"{c} dm"):
        return None
    return montar_texto([
        "Parede, chão e escada formam um triângulo retângulo; a escada é a hipotenusa.",
        f"Teorema de Pitágoras: L² = {x}² + {y}² = {x * x} + {y * y} = {c * c}.",
        f"L = √{c * c} = {c} dm."], a, g,
        erros(a, g, [(f"{x + y} dm", "somou os catetos; a hipotenusa não é a soma dos lados."), (f"{y - x} dm", "subtraiu os catetos.")]))


@resolvedor("m_pa")
def _(e, a, g):
    a1, d, n = int(nums(e)[0]), int(nums(e.split("aumenta")[1])[0]), int(re.search(r"Na (\d+)ª", e).group(1))
    an = a1 + (n - 1) * d
    if not confere(a, g, f"{an} km"):
        return None
    return montar_texto([
        f"As distâncias formam uma PA com a₁ = {a1} e razão r = {d}.",
        f"Termo geral: aₙ = a₁ + (n − 1)·r.",
        f"a_{n} = {a1} + ({n} − 1)·{d} = {a1} + {(n - 1) * d} = {an} km."], a, g,
        erros(a, g, [(f"{a1 + n * d} km", "usou n·r em vez de (n − 1)·r."), (f"{a1 * n} km", "multiplicou a 1ª semana pelo número de semanas.")]))


@resolvedor("m_pg")
def _(e, a, g):
    a1, q, n = int(nums(e)[0]), int(nums(e.split("multiplicada por")[1])[0]), int(re.search(r"na (\d+)ª", e).group(1))
    an = a1 * q ** (n - 1)
    if not confere(a, g, f"{br(an)} mil células"):
        return None
    return montar_texto([
        f"As contagens formam uma PG com a₁ = {a1} mil e razão q = {q}.",
        "Termo geral: aₙ = a₁ · q^(n − 1).",
        f"a_{n} = {a1} · {q}^{n - 1} = {a1} · {q ** (n - 1)} = {br(an)} mil células."], a, g,
        erros(a, g, [(f"{br(a1 * q ** n)} mil células", "usou o expoente n em vez de n − 1 (a 1ª contagem já é a₁).")]))


@resolvedor("m_prob_urna")
def _(e, a, g):
    az, ve, vd = [int(x) for x in re.findall(r"(\d+) (?:bolas )?(?:azuis|vermelhas|verdes)", e)]
    cor = e.split("ser ")[-1].split(" é")[0]
    qt = {"azui": az, "azul": az, "vermelha": ve, "verde": vd}[cor]; cor = "azul" if cor == "azui" else cor; tot = az + ve + vd; p = Fraction(qt, tot)
    if not confere(a, g, br(p)):
        return None
    return montar_texto([
        "Probabilidade = casos favoráveis ÷ casos possíveis (todas as bolas têm a mesma chance).",
        f"Total de bolas = {az} + {ve} + {vd} = {tot}. Bolas {cor}s (favoráveis) = {qt}.",
        f"P = {qt}/{tot}" + (f" = {br(p)} (simplificando)." if p.denominator != tot else ".")], a, g,
        erros(a, g, [(br(Fraction(tot - qt, tot)), "é a probabilidade de NÃO sair essa cor."),
                     (br(Fraction(qt, tot - qt)) if tot - qt else "", "dividiu pelos casos desfavoráveis em vez do total.")]))


@resolvedor("m_comb")
def _(e, a, g):
    n, k = int(nums(e)[0]), int(nums(e.split("comissão de")[1])[0]); res = math.comb(n, k)
    if not confere(a, g, br(res)):
        return None
    return montar_texto([
        "Sem cargos distintos, a ordem de escolha não importa: é combinação.",
        f"C({n},{k}) = {n}! / ({k}!·({n}−{k})!) = " + " × ".join(str(n - i) for i in range(k)) + f" ÷ {math.factorial(k)} = {br(res)}."], a, g,
        erros(a, g, [(br(math.perm(n, k)), "é arranjo: contou a mesma comissão várias vezes, em ordens diferentes."),
                     (br(n ** k), "permitiu repetir a mesma pessoa.")]))


@resolvedor("m_escala")
def _(e, a, g):
    esc = nums(e.split("1 :")[1])[0]; cm = nums(e.split("mede")[1])[0]; km = cm * esc / 100000
    f = lambda x: f"{br(x, 2) if x % 1 else br(x)} km"
    if not confere(a, g, f(km)):
        return None
    return montar_texto([
        f"Escala 1 : {br(esc)} → 1 cm no mapa = {br(esc)} cm no real.",
        f"1) Distância real = {br(cm)} × {br(esc)} = {br(cm * esc)} cm.",
        f"2) Conversão: 1 km = 100 000 cm → {br(cm * esc)} ÷ 100 000 = {f(km)}."], a, g,
        erros(a, g, [(f(km * 10), "errou a conversão de cm para km por um fator 10."), (f(km / 10), "errou a conversão de cm para km por um fator 10.")]))


@resolvedor("m_vazao")
def _(e, a, g):
    q = nums(e.split("despeja")[1])[0]; v = nums(e.split("vazio de")[1])[0]; t = int(v // q)
    f = lambda m: f"{m // 60} h {m % 60} min" if m >= 60 else f"{m} min"
    if not confere(a, g, f(t)):
        return None
    return montar_texto([
        "Tempo = volume ÷ vazão.",
        f"t = {br(v)} L ÷ {br(q)} L/min = {t} min" + (f" = {t // 60} h {t % 60} min (pois 1 h = 60 min)." if t >= 60 else ".")], a, g)


@resolvedor("m_juros_compostos")
def _(e, a, g):
    c = nums(e.split("R$")[1])[0]; i = int(nums(e.split("compostos de")[1])[0]); t = int(nums(e.split("Após")[1])[0])
    m = c * (1 + i / 100) ** t
    if not confere(a, g, brl(m)):
        return None
    return montar_texto([
        "Juros compostos: M = C · (1 + i)^t.",
        f"M = {brl(c)} · (1 + {br(i / 100, 2)})^{t} = {brl(c)} · {br((1 + i / 100) ** t, 4)} = {brl(m)}."], a, g,
        erros(a, g, [(brl(c * (1 + i * t / 100)), "calculou com juros simples."), (brl(m - c), "são só os juros, não o montante.")]))


@resolvedor("m_variacao")
def _(e, a, g):
    x, y = [int(v) for v in re.findall(r"de (\d+) para (\d+)", e)[0]]
    v = (y - x) / x * 100
    if not confere(a, g, f"{br(abs(v), 1)}%"):
        return None
    return montar_texto([
        "Variação percentual = (valor final − valor inicial) ÷ valor inicial × 100%.",
        f"({y} − {x}) ÷ {x} × 100% = {y - x} ÷ {x} × 100% = {br(v, 1)}% → {'aumento' if v > 0 else 'redução'} de {br(abs(v), 1)}%."], a, g,
        erros(a, g, [(f"{br(abs((y - x) / y * 100), 1)}%", "dividiu pelo valor final; a referência é o valor inicial.")]))


@resolvedor("m_circulo")
def _(e, a, g):
    r_ = int(nums(e)[0]); area = "área" in e
    v = 3 * r_ ** 2 if area else 2 * 3 * r_; un = "m²" if area else "m"
    if not confere(a, g, f"{v} {un}"):
        return None
    passo = (f"Área do círculo: A = π·r² = 3 × {r_}² = 3 × {r_ * r_} = {v} m²." if area
             else f"Comprimento da circunferência: C = 2·π·r = 2 × 3 × {r_} = {v} m.")
    return montar_texto([passo], a, g, erros(a, g, [((f"{2 * 3 * r_} m²" if area else f"{3 * r_ ** 2} m"), "confundiu a fórmula da área com a do comprimento.")]))


@resolvedor("m_vertice")
def _(e, a, g):
    m = re.search(r"−(\d+)t² \+ (\d+)t \+ (\d+)", e); A, B, C = -int(m.group(1)), int(m.group(2)), int(m.group(3))
    xv = -B / (2 * A); yv = A * xv ** 2 + B * xv + C
    if not (confere(a, g, f"{br(yv)} m") or confere(a, g, f"{int(yv)} m")):
        return None
    return montar_texto([
        "Como o coeficiente de t² é negativo, a parábola tem concavidade para baixo: a altura máxima é o y do vértice.",
        f"1) t_v = −b/(2a) = −{B}/(2·({A})) = {br(xv)} s.",
        f"2) h(t_v) = {A}·{br(xv)}² + {B}·{br(xv)} + {C} = {br(A * xv * xv)} + {br(B * xv)} + {C} = {br(yv)} m."], a, g,
        erros(a, g, [(f"{br(xv)} m", "é o instante do máximo (t_v), não a altura."), (f"{C} m", "é a altura inicial h(0).")]))


@resolvedor("m_sistema")
def _(e, a, g):
    pa, pb = [int(x) for x in re.findall(r"R\$ (\d+),00", e)[:2]]; tot = int(nums(e.split("comprou")[1])[0]); val = int(re.findall(r"R\$ (\d+),00", e)[2])
    x = (val - pb * tot) / (pa - pb)
    if x % 1 or not confere(a, g, str(int(x))):
        return None
    x = int(x)
    return montar_texto([
        "Sejam s = sucos e c = sanduíches.",
        f"s + c = {tot}  e  {pa}s + {pb}c = {val}.",
        f"Da 1ª: c = {tot} − s. Substituindo: {pa}s + {pb}({tot} − s) = {val} ⇒ {pa - pb}s = {val} − {pb * tot} = {val - pb * tot} ⇒ s = {x}.",
        f"Verificação: {x} sucos e {tot - x} sanduíches → {pa}·{x} + {pb}·{tot - x} = {val}. ✔"], a, g,
        erros(a, g, [(str(tot - x), "é a quantidade de sanduíches, não de sucos.")]))


@resolvedor("m_mmc")
def _(e, a, g):
    h0 = int(nums(e.split("às")[1])[0]); x, y = [int(v) for v in re.findall(r"a cada (\d+) minutos", e)]
    m = x * y // math.gcd(x, y); tot = h0 * 60 + m
    if not confere(a, g, f"{tot // 60} h {tot % 60:02d} min"):
        return None
    return montar_texto([
        "Os ônibus voltam a coincidir após um múltiplo comum dos intervalos; a primeira vez é no MMC.",
        f"MMC({x}, {y}) = {x}·{y} ÷ MDC({x}, {y}) = {x * y} ÷ {math.gcd(x, y)} = {m} min.",
        f"{h0} h + {m} min = {tot // 60} h {tot % 60:02d} min."], a, g,
        erros(a, g, [(f"{(h0 * 60 + x * y) // 60} h {(h0 * 60 + x * y) % 60:02d} min", "usou o produto dos intervalos, que é múltiplo comum mas não necessariamente o menor.")]))


@resolvedor("m_divisao_proporcional")
def _(e, a, g):
    p, q = [int(x) for x in re.search(r"razão (\d+) : (\d+)", e).groups()]; tot = nums(e.split("lucro de R$")[1])[0]
    k = tot / (p + q)
    if not confere(a, g, brl(p * k)):
        return None
    return montar_texto([
        f"Dividir na razão {p} : {q} = dividir em {p} + {q} = {p + q} partes iguais.",
        f"1) Valor de cada parte: {brl(tot)} ÷ {p + q} = {brl(k)}.",
        f"2) A primeira pessoa recebe {p} partes: {p} × {brl(k)} = {brl(p * k)}."], a, g,
        erros(a, g, [(brl(q * k), "é a parte do(a) sócio(a)."), (brl(tot / 2), "dividiu igualmente, ignorando a razão.")]))


@resolvedor("m_unidades")
def _(e, a, g):
    m = re.search(r"Convertendo (" + NUM + r") (\S+) para (\S+),", e); v, de, para = nb(m.group(1)), m.group(2), m.group(3)
    fat = 60 if de == "h" else 1000; res = v * fat
    if not confere(a, g, f"{br(res, 1)} {para}"):
        return None
    rel = {"L": "1 L = 1 000 mL", "m³": "1 m³ = 1 000 L", "km": "1 km = 1 000 m", "kg": "1 kg = 1 000 g", "h": "1 h = 60 min"}[de]
    return montar_texto([f"Relação: {rel}.", f"{br(v, 2)} × {fat} = {br(res, 1)} {para}."], a, g)


@resolvedor("m_amplitude")
def _(e, a, g):
    xs = [int(x) for x in re.findall(r"\d+", e.split("foram")[1])]
    if not confere(a, g, str(max(xs) - min(xs))):
        return None
    return montar_texto([
        "Amplitude = maior valor − menor valor.",
        f"Maior = {max(xs)}; menor = {min(xs)}. Amplitude = {max(xs)} − {min(xs)} = {max(xs) - min(xs)}."], a, g,
        erros(a, g, [(str(max(xs)), "é o maior valor, não a amplitude."), (str(max(xs) + min(xs)), "somou em vez de subtrair.")]))


@resolvedor("m_anagramas")
def _(e, a, g):
    w = re.search(r"palavra (\w+)\?", e).group(1); cnt = Counter(w); res = math.factorial(len(w))
    rep = {k: v for k, v in cnt.items() if v > 1}
    for v in rep.values():
        res //= math.factorial(v)
    if not confere(a, g, br(res)):
        return None
    p = [f"A palavra {w} tem {len(w)} letras."]
    if rep:
        p.append("Letras repetidas: " + ", ".join(f"{k} ({v} vezes)" for k, v in rep.items()) + " — permutação com repetição.")
        p.append(f"P = {len(w)}! ÷ (" + " · ".join(f"{v}!" for v in rep.values()) + f") = {br(math.factorial(len(w)))} ÷ {math.prod(math.factorial(v) for v in rep.values())} = {br(res)}.")
    else:
        p.append(f"Todas as letras são distintas: P = {len(w)}! = {br(res)}.")
    return montar_texto(p, a, g, erros(a, g, [(br(math.factorial(len(w))), "não descontou as trocas entre letras repetidas.")]) if rep else ())


# ======================================================================= FÍSICA
@resolvedor("f_vm")
def _(e, a, g):
    d, t = nums(e)[0], nums(e.split("em")[1])[0]
    if not confere(a, g, f"{br(d / t)} km/h"):
        return None
    return montar_texto(["Velocidade média = distância ÷ tempo.", f"v = {br(d)} km ÷ {br(t, 1)} h = {br(d / t)} km/h."], a, g,
                        erros(a, g, [(f"{br(d * t, 1)} km/h", "multiplicou distância por tempo.")]))


@resolvedor("f_torricelli")
def _(e, a, g):
    v = nums(e)[0]; ac = nums(e.split("desaceleração constante de")[1])[0]; vs = v / 3.6; d = vs ** 2 / (2 * ac)
    if not confere(a, g, f"{br(d, 1)} m"):
        return None
    return montar_texto([
        f"1) Converter a velocidade: {br(v)} km/h ÷ 3,6 = {br(vs, 1)} m/s.",
        "2) Equação de Torricelli com velocidade final zero: 0 = v₀² − 2·a·d ⇒ d = v₀²/(2a).",
        f"3) d = {br(vs, 1)}² / (2 × {br(ac, 1)}) = {br(vs * vs, 1)} / {br(2 * ac, 1)} = {br(d, 1)} m."], a, g,
        erros(a, g, [(f"{br(v * v / (2 * ac), 1)} m", "não converteu km/h para m/s."), (f"{br(vs * vs / ac, 1)} m", "esqueceu o fator 2 do denominador.")]))


@resolvedor("f_newton")
def _(e, a, g):
    m, ac = nums(e)[0], nums(e.split("aceleração de")[1])[0]
    if not confere(a, g, f"{br(m * ac, 1)} N"):
        return None
    return montar_texto(["2ª Lei de Newton: F = m · a.", f"F = {br(m)} kg × {br(ac, 1)} m/s² = {br(m * ac, 1)} N."], a, g,
                        erros(a, g, [(f"{br(m / ac, 1)} N", "dividiu a massa pela aceleração.")]))


@resolvedor("f_ec")
def _(e, a, g):
    m, v = nums(e)[0], nums(e.split("move-se a")[1])[0]; ec = m * v * v / 2
    if not confere(a, g, f"{br(ec)} J"):
        return None
    return montar_texto(["Energia cinética: Ec = m·v²/2.", f"Ec = {br(m)} × {br(v)}² / 2 = {br(m)} × {br(v * v)} / 2 = {br(ec)} J."], a, g,
                        erros(a, g, [(f"{br(m * v)} J", "esqueceu de elevar a velocidade ao quadrado e de dividir por 2."),
                                     (f"{br(m * v * v)} J", "esqueceu de dividir por 2.")]))


@resolvedor("f_ep")
def _(e, a, g):
    m, h = nums(e.split("corpo de")[1])[0], nums(e.split("elevado a")[1])[0]
    if not confere(a, g, f"{br(m * 10 * h)} J"):
        return None
    return montar_texto(["Energia potencial gravitacional: Ep = m·g·h.", f"Ep = {br(m)} × 10 × {br(h)} = {br(m * 10 * h)} J."], a, g,
                        erros(a, g, [(f"{br(m * h)} J", "esqueceu a aceleração da gravidade g = 10 m/s².")]))


@resolvedor("f_consumo")
def _(e, a, g):
    p = nb(re.search(r"(" + NUM + r") W", e).group(1)); h = nums(e.split("ligado")[1])[0]; d = nums(e.split("durante")[1])[0]; t = nums(e.split("R$")[1])[0]
    kwh = p / 1000 * h * d; c = kwh * t
    if not confere(a, g, brl(c)):
        return None
    return montar_texto([
        "Energia (kWh) = potência (kW) × tempo de uso (h).",
        f"1) Potência: {br(p)} W = {br(p / 1000, 3)} kW.",
        f"2) Tempo total: {br(h, 2)} h/dia × {br(d)} dias = {br(h * d, 2)} h.",
        f"3) Energia: {br(p / 1000, 3)} × {br(h * d, 2)} = {br(kwh, 2)} kWh.",
        f"4) Custo: {br(kwh, 2)} kWh × {brl(t)} = {brl(c)}."], a, g,
        erros(a, g, [(brl(p * h * d * t), "não converteu W para kW (÷1 000)."), (brl(c / d), "é o custo de apenas 1 dia.")]))


@resolvedor("f_ohm")
def _(e, a, g):
    R_, i = nums(e)[0], nums(e.split("corrente elétrica de")[1])[0]
    if not confere(a, g, f"{br(R_ * i, 1)} V"):
        return None
    return montar_texto(["1ª Lei de Ohm: U = R · i.", f"U = {br(R_)} Ω × {br(i, 1)} A = {br(R_ * i, 1)} V."], a, g,
                        erros(a, g, [(f"{br(R_ / i, 1)} V", "dividiu R por i.")]))


@resolvedor("f_serie_paralelo")
def _(e, a, g):
    x, y = [int(v) for v in re.findall(r"(\d+) Ω", e)[:2]]; serie = "série" in e
    eq = x + y if serie else Fraction(x * y, x + y)
    if not confere(a, g, f"{int(eq)} Ω"):
        return None
    p = (["Em série, as resistências se somam: Req = R₁ + R₂.", f"Req = {x} + {y} = {x + y} Ω."] if serie else
         ["Em paralelo (dois resistores): Req = (R₁·R₂)/(R₁ + R₂).", f"Req = ({x}·{y})/({x} + {y}) = {x * y}/{x + y} = {int(eq)} Ω.",
          "Observe que, em paralelo, Req é menor que a menor das resistências."])
    return montar_texto(p, a, g, erros(a, g, [((f"{x * y // (x + y)} Ω" if serie else f"{x + y} Ω"), "usou a fórmula da outra associação (série × paralelo).")]))


@resolvedor("f_calor")
def _(e, a, g):
    m = nums(e.split("aquecer")[1])[0]; tf = int(re.search(r"a (\d+) °C", e).group(1)); dt = tf - 20
    if not confere(a, g, f"{br(m * dt)} cal"):
        return None
    return montar_texto(["Calor sensível: Q = m · c · ΔT.", f"ΔT = {tf} − 20 = {dt} °C.", f"Q = {br(m)} × 1 × {dt} = {br(m * dt)} cal."], a, g,
                        erros(a, g, [(f"{br(m * tf)} cal", "usou a temperatura final no lugar da variação ΔT.")]))


@resolvedor("f_densidade")
def _(e, a, g):
    m, v = nums(e)[0], nums(e.split("ocupa")[1])[0]
    if not confere(a, g, f"{br(m / v, 2)} g/cm³"):
        return None
    return montar_texto(["Densidade = massa ÷ volume.", f"d = {br(m)} g ÷ {br(v)} cm³ = {br(m / v, 2)} g/cm³."], a, g,
                        erros(a, g, [(f"{br(v / m, 2)} g/cm³", "dividiu o volume pela massa.")]))


@resolvedor("f_pressao")
def _(e, a, g):
    F, A = nums(e)[0], nums(e.split("área de")[1])[0]
    if not confere(a, g, f"{br(F / A, 1)} Pa"):
        return None
    return montar_texto(["Pressão = força ÷ área.", f"p = {br(F)} N ÷ {br(A, 2)} m² = {br(F / A, 1)} Pa (N/m²)."], a, g,
                        erros(a, g, [(f"{br(F * A, 1)} Pa", "multiplicou força por área.")]))


@resolvedor("f_onda")
def _(e, a, g):
    lam, f = nums(e.split("onda de")[1])[0], nums(e.split("frequência de")[1])[0]
    if not confere(a, g, f"{br(lam * f, 1)} m/s"):
        return None
    return montar_texto(["Equação fundamental da ondulatória: v = λ · f.", f"v = {br(lam, 1)} m × {br(f)} Hz = {br(lam * f, 1)} m/s."], a, g,
                        erros(a, g, [(f"{br(f / lam, 1)} m/s", "dividiu a frequência pelo comprimento de onda.")]))


@resolvedor("f_queda")
def _(e, a, g):
    t = nums(e.split("Após")[1])[0]
    if not confere(a, g, f"{br(5 * t * t)} m"):
        return None
    return montar_texto(["Queda livre a partir do repouso: h = g·t²/2.", f"h = 10 × {br(t)}² / 2 = 5 × {br(t * t)} = {br(5 * t * t)} m."], a, g,
                        erros(a, g, [(f"{br(10 * t)} m", "usou v = g·t (é a velocidade, em m/s, não a distância)."),
                                     (f"{br(10 * t * t)} m", "esqueceu de dividir por 2.")]))


@resolvedor("f_mru_tempo")
def _(e, a, g):
    d, v = nums(e)[0], nums(e.split("constante de")[1])[0]; t = int(d / v * 60)
    fmt = lambda m: f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"
    if not confere(a, g, fmt(t)):
        return None
    return montar_texto(["Movimento uniforme: t = distância ÷ velocidade.",
                         f"t = {br(d)} km ÷ {br(v)} km/h = {br(d / v, 2)} h = {br(d / v, 2)} × 60 min = {t} min" + (f" = {fmt(t)}." if t >= 60 else ".")], a, g)


@resolvedor("f_trabalho")
def _(e, a, g):
    F, d = nums(e.split("constante de")[1])[0], nums(e.split("deslocando-a")[1])[0]
    if not confere(a, g, f"{br(F * d)} J"):
        return None
    return montar_texto(["Força constante na mesma direção e sentido do deslocamento: τ = F · d (cos 0° = 1).",
                         f"τ = {br(F)} N × {br(d)} m = {br(F * d)} J."], a, g)


@resolvedor("f_potencia_mec")
def _(e, a, g):
    m, h, t = nums(e.split("carga de")[1])[0], nums(e.split("a ")[2])[0] if False else nums(e.split("kg a")[1])[0], nums(e.split("altura em")[1])[0]
    P = m * 10 * h / t
    if not confere(a, g, f"{br(P)} W"):
        return None
    return montar_texto(["Com velocidade constante, o motor realiza trabalho igual ao ganho de energia potencial: τ = m·g·h.",
                         f"τ = {br(m)} × 10 × {br(h)} = {br(m * 10 * h)} J.",
                         f"Potência = τ ÷ t = {br(m * 10 * h)} J ÷ {br(t)} s = {br(P)} W."], a, g,
                        erros(a, g, [(f"{br(m * 10 * h)} W", "é o trabalho (J); faltou dividir pelo tempo.")]))


@resolvedor("f_dilatacao")
def _(e, a, g):
    L0 = nums(e.split("mede")[1])[0]; al = nums(e.split("é ")[1])[0]; tf = int(re.search(r"até (\d+) °C", e).group(1)); dT = tf - 20
    dL = L0 * al * 1e-6 * dT * 1000
    if not confere(a, g, f"{br(dL, 2)} mm"):
        return None
    return montar_texto(["Dilatação linear: ΔL = L₀ · α · ΔT.",
                         f"ΔT = {tf} − 20 = {dT} °C.",
                         f"ΔL = {br(L0)} m × {br(al)}×10⁻⁶ °C⁻¹ × {dT} °C = {br(dL / 1000, 5)} m = {br(dL, 2)} mm."], a, g,
                        erros(a, g, [(f"{br(L0 * al * 1e-6 * tf * 1000, 2)} mm", "usou a temperatura final no lugar de ΔT.")]))


@resolvedor("f_eco")
def _(e, a, g):
    t = nums(e.split("eco")[1])[0]
    if not confere(a, g, f"{br(340 * t / 2, 1)} m"):
        return None
    return montar_texto(["O som vai até o paredão e volta: percorre 2d no tempo t.",
                         f"2d = v·t = 340 × {br(t, 1)} = {br(340 * t, 1)} m ⇒ d = {br(340 * t / 2, 1)} m."], a, g,
                        erros(a, g, [(f"{br(340 * t, 1)} m", "esqueceu que o som percorre ida e volta.")]))


@resolvedor("f_carga")
def _(e, a, g):
    i, t = nums(e.split("constante de")[1])[0], nums(e.split("durante")[1])[0]
    if not confere(a, g, f"{br(i * t, 1)} C"):
        return None
    return montar_texto(["Intensidade de corrente: i = Q/Δt ⇒ Q = i · Δt.", f"Q = {br(i, 1)} A × {br(t)} s = {br(i * t, 1)} C."], a, g)


@resolvedor("f_potencia_eletrica")
def _(e, a, g):
    U, i = nums(e.split("tensão de")[1])[0], nums(e.split("corrente de")[1])[0]
    if not confere(a, g, f"{br(U * i, 1)} W"):
        return None
    return montar_texto(["Potência elétrica: P = U · i.", f"P = {br(U)} V × {br(i, 1)} A = {br(U * i, 1)} W."], a, g,
                        erros(a, g, [(f"{br(U / i, 1)} W", "dividiu tensão por corrente (isso dá a resistência, em Ω).")]))


# ======================================================================= QUÍMICA
def _composto(e):
    for nome, comp, f in T.COMPOSTOS:
        if f"({f})" in e:
            return nome, comp, f
    raise ValueError


def _calc_M(comp):
    partes = [f"{n}×{br(T.MASSAS[el], 1)}" if n > 1 else br(T.MASSAS[el], 1) for el, n in comp.items()]
    return " + ".join(partes), T.massa_molar(comp)


@resolvedor("q_massa_molar")
def _(e, a, g):
    nome, comp, f = _composto(e); conta, M = _calc_M(comp)
    if not confere(a, g, f"{br(M, 1)} g/mol"):
        return None
    return montar_texto([f"Massa molar = soma das massas atômicas de todos os átomos da fórmula {f}.",
                         f"M = {conta} = {br(M, 1)} g/mol."], a, g,
                        erros(a, g, [(f"{br(sum(T.MASSAS[x] for x in comp), 1)} g/mol", "somou cada elemento uma só vez, ignorando os índices da fórmula.")]))


@resolvedor("q_mols")
def _(e, a, g):
    nome, comp, f = _composto(e); conta, M = _calc_M(comp); m = nums(e.split("amostra de")[1])[0]
    if not confere(a, g, f"{br(m / M, 2)} mol"):
        return None
    return montar_texto([f"1) Massa molar de {f}: {conta} = {br(M, 1)} g/mol.",
                         f"2) n = m ÷ M = {br(m, 2)} g ÷ {br(M, 1)} g/mol = {br(m / M, 2)} mol."], a, g,
                        erros(a, g, [(f"{br(m * M, 2)} mol", "multiplicou a massa pela massa molar.")]))


@resolvedor("q_conc_comum")
def _(e, a, g):
    m, v = nums(e)[0], nums(e.split("completar")[1])[0]
    if not confere(a, g, f"{br(m / v, 2)} g/L"):
        return None
    return montar_texto(["Concentração comum: C = massa de soluto ÷ volume de solução.", f"C = {br(m)} g ÷ {br(v, 2)} L = {br(m / v, 2)} g/L."], a, g,
                        erros(a, g, [(f"{br(m * v, 2)} g/L", "multiplicou massa por volume.")]))


@resolvedor("q_diluicao")
def _(e, a, g):
    v1 = nums(e)[0]; c1 = nums(e.split("solução")[1])[0]; v2 = nums(e.split("até")[1])[0]
    c2 = c1 * v1 / v2
    if not confere(a, g, f"{br(c2, 3)} mol/L"):
        return None
    return montar_texto(["Na diluição, a quantidade de soluto não muda: C₁·V₁ = C₂·V₂.",
                         f"C₂ = C₁·V₁/V₂ = {br(c1, 1)} × {br(v1)} / {br(v2)} = {br(c2, 3)} mol/L."], a, g,
                        erros(a, g, [(f"{br(c1 * v2 / v1, 3)} mol/L", "inverteu os volumes (a solução diluída fica MENOS concentrada).")]))


@resolvedor("q_ph")
def _(e, a, g):
    k = int(re.search(r"10\^\{-(\d+)\}", e).group(1)); h = "[H⁺]" in e
    ph = k if h else 14 - k; car = "ácida" if ph < 7 else ("neutra" if ph == 7 else "básica")
    if not confere(a, g, f"{ph} e {car}"):
        return None
    p = ([f"pH = −log[H⁺] = −log(10⁻{k}) = {k}."] if h else
         [f"pOH = −log[OH⁻] = −log(10⁻{k}) = {k}.", f"A 25 °C, pH + pOH = 14 ⇒ pH = 14 − {k} = {ph}."])
    p.append(f"pH {'< 7 → ácida' if ph < 7 else ('= 7 → neutra' if ph == 7 else '> 7 → básica')}.")
    return montar_texto(p, a, g)


@resolvedor("q_meia_vida")
def _(e, a, g):
    t = nums(e.split("meia-vida de")[1])[0]; m0 = nums(e.split("Partindo de")[1])[0]; tt = nums(e.split("após")[1])[0]
    n = int(tt // t); m = m0 / 2 ** n
    if not confere(a, g, f"{br(m, 2)} g"):
        return None
    seq = " → ".join(br(m0 / 2 ** i, 2) for i in range(n + 1))
    return montar_texto([f"Número de meias-vidas: {br(tt)} ÷ {br(t)} = {n}.", f"A cada meia-vida a massa cai pela metade: {seq} g.",
                         f"m = m₀ / 2ⁿ = {br(m0)} / 2^{n} = {br(m, 2)} g."], a, g,
                        erros(a, g, [(f"{br(m0 - m, 2)} g", "é a massa que DESINTEGROU, não a que resta."),
                                     (f"{br(m0 / (2 * n), 2)} g", "dividiu por 2n em vez de 2ⁿ.")]))


@resolvedor("q_particulas")
def _(e, a, g):
    z = int(nums(e.split("número atômico")[1])[0]); A = int(nums(e.split("número de massa")[1])[0])
    perg = re.search(r"número de (nêutrons|prótons|elétrons)", e).group(1)
    corr = {"nêutrons": A - z, "prótons": z, "elétrons": z}[perg]
    if not confere(a, g, str(corr)):
        return None
    return montar_texto([f"Z (número atômico) = prótons = {z}. Átomo neutro ⇒ elétrons = prótons = {z}.",
                         f"A (número de massa) = prótons + nêutrons ⇒ nêutrons = A − Z = {A} − {z} = {A - z}.",
                         f"Logo, o número de {perg} é {corr}."], a, g)


@resolvedor("q_simbolo")
def _(e, a, g):
    for nome, s, z in T.ELEMENTOS:
        if f"elemento {nome.lower()} é" in e or f"símbolo {s} é" in e:
            ok = s if "símbolo químico do elemento" in e else nome.lower()
            if not confere(a, g, ok):
                return None
            outros = []
            for i, alt in enumerate(a):
                for n2, s2, z2 in T.ELEMENTOS:
                    if alt in (s2, n2.lower()) and "ABCDE"[i] != g:
                        outros.append(f"• ({'ABCDE'[i]}) {alt}: {'é o símbolo do ' + n2.lower() if alt == s2 else 'tem símbolo ' + s2}.")
            return montar_texto([f"O elemento {nome.lower()} tem símbolo {s} (número atômico {z})."], a, g, outros)
    return None


@resolvedor("q_molaridade")
def _(e, a, g):
    nome, comp, f = _composto(e); conta, M = _calc_M(comp); m = nums(e.split("Dissolveram-se")[1])[0]; v = nums(e.split("obtendo-se")[1])[0]
    n = m / M
    if not confere(a, g, f"{br(n / v, 2)} mol/L"):
        return None
    return montar_texto([f"1) Massa molar de {f}: {conta} = {br(M, 1)} g/mol.", f"2) n = {br(m, 2)} g ÷ {br(M, 1)} g/mol = {br(n, 2)} mol.",
                         f"3) Concentração = n ÷ V = {br(n, 2)} mol ÷ {br(v, 2)} L = {br(n / v, 2)} mol/L."], a, g,
                        erros(a, g, [(f"{br(m / v, 2)} mol/L", "dividiu a massa (g) pelo volume: isso é g/L, não mol/L.")]))


@resolvedor("q_percentual")
def _(e, a, g):
    nome, comp, f = _composto(e); el = re.search(r"elemento (\w+) no", e).group(1); M = T.massa_molar(comp)
    p = T.MASSAS[el] * comp[el] / M * 100
    if not confere(a, g, f"{br(round(p, 1), 1)}%"):
        return None
    return montar_texto([f"1) Massa molar de {f} = {br(M, 1)} g/mol.",
                         f"2) Massa de {el} em 1 mol: {comp[el]} × {br(T.MASSAS[el], 1)} = {br(T.MASSAS[el] * comp[el], 1)} g.",
                         f"3) %{el} = {br(T.MASSAS[el] * comp[el], 1)} ÷ {br(M, 1)} × 100% ≈ {br(round(p, 1), 1)}%."], a, g,
                        erros(a, g, [(f"{br(round(comp[el] / sum(comp.values()) * 100, 1), 1)}%", "usou a proporção de ÁTOMOS, não de massa.")]))


@resolvedor("q_gas_ideal")
def _(e, a, g):
    V = nums(e.split("recipiente de")[1])[0]; n = nums(e.split("contém")[1])[0]; Tk = int(nums(e.split("gás ideal a")[1])[0])
    P = n * 0.082 * Tk / V
    if not confere(a, g, f"{br(P, 2)} atm"):
        return None
    return montar_texto(["Equação de Clapeyron: P·V = n·R·T ⇒ P = n·R·T/V.",
                         f"P = {br(n, 1)} × 0,082 × {Tk} / {br(V, 1)} = {br(n * 0.082 * Tk, 2)} / {br(V, 1)} = {br(P, 2)} atm."], a, g)


@resolvedor("q_ppm")
def _(e, a, g):
    mg, L = nums(e)[0], nums(e.split("mg de um contaminante em")[1])[0]
    if not confere(a, g, f"{br(mg / L, 2)} ppm"):
        return None
    return montar_texto(["Com densidade da água 1 kg/L, 1 L de água tem 1 kg = 10⁶ mg; logo, 1 mg/L = 1 ppm.",
                         f"Concentração = {br(mg, 1)} mg ÷ {br(L)} L = {br(mg / L, 2)} mg/L = {br(mg / L, 2)} ppm."], a, g)


@resolvedor("q_lavoisier")
def _(e, a, g):
    x, y = nums(e.split("fechado,")[1])[0], nums(e.split("reagem completamente com")[1])[0]
    if not confere(a, g, f"{br(x + y)} g"):
        return None
    return montar_texto(["Lei de Lavoisier (conservação da massa): em sistema fechado, massa dos reagentes = massa dos produtos.",
                         f"m(produto) = {br(x)} g + {br(y)} g = {br(x + y)} g."], a, g)


# ======================================================================= BIOLOGIA
@resolvedor("b_mendel")
def _(e, a, g):
    cruz = re.search(r"cruzamento (\S+ × \S+),", e).group(1); p1, p2 = cruz.split(" × ")
    dom = "(alelo A)" in e and e.split("apresentar ")[1].split(" é")[0] == e.split("o caráter ")[1].split(" (alelo A)")[0]
    filhos = [x + y for x in p1 for y in p2]; filhos = ["".join(sorted(f)) for f in filhos]
    pdom = Fraction(sum(1 for f in filhos if "A" in f), 4); p = pdom if dom else 1 - pdom
    if not confere(a, g, br(p)):
        return None
    return montar_texto([f"Quadro de Punnett do cruzamento {p1} × {p2}: gametas {', '.join(p1)} × {', '.join(p2)}.",
                         f"Descendentes possíveis (igualmente prováveis): {', '.join(filhos)}.",
                         f"Fenótipo {'dominante: genótipos com pelo menos um A' if dom else 'recessivo: só o genótipo aa'} → "
                         f"{sum(1 for f in filhos if ('A' in f) == dom)} de 4 = {br(p)}."], a, g)


@resolvedor("b_energia")
def _(e, a, g):
    E = nums(e.split("fixam")[1])[0]
    niv = {"primários": 2, "secundários": 3, "terciários": 4}[re.search(r"consumidores (\w+)", e).group(1)]
    res = E / 10 ** (niv - 1)
    if not confere(a, g, f"{br(res)} kcal"):
        return None
    cad = " → ".join(br(E / 10 ** i) for i in range(niv))
    return montar_texto(["Só cerca de 10% da energia passa a cada nível trófico (o resto é gasto na respiração, calor e não aproveitado).",
                         f"Produtores (1º nível) → {niv - 1} transferências até o nível pedido: {cad} kcal.",
                         f"Energia = {br(E)} × 0,1^{niv - 1} = {br(res)} kcal."], a, g,
                        erros(a, g, [(f"{br(E / 10 ** niv)} kcal", "fez uma transferência a mais (contou os produtores como consumidores).")]))


def _pareada(tabela, ip, ir, e, a, g, rot_item, rot_resp, intro=""):
    cands = [x for x in tabela if f"“{x[ip]}”" in e] or [x for x in tabela if str(x[ip]) in e]
    alvo = max(cands, key=lambda x: len(str(x[ip]))) if cands else None
    if alvo is None or not confere(a, g, str(alvo[ir])):
        return None
    mapa = {}
    for x in tabela:
        mapa.setdefault(str(x[ir]), x)
    outros = []
    for i, alt in enumerate(a):
        l = "ABCDE"[i]
        if l != g and alt in mapa:
            outros.append(f"• ({l}) {alt}: corresponde a {rot_item} {mapa[alt][ip]}, não a {alvo[ip]}.")
    p = ([intro] if intro else []) + [f"{rot_item[0].upper() + rot_item[1:]} {alvo[ip]} → {rot_resp}: {alvo[ir]}."]
    return montar_texto(p, a, g, outros)


def _assoc(pares, e, a, g, rot="Associação correta"):
    certo = {}
    for x, y in pares:
        certo.setdefault(x, set()).add(y)
    alt_ok = a["ABCDE".index(g)]
    def ok(alt):
        try:
            return all(par.split(" – ", 1)[1] in certo.get(par.split(" – ", 1)[0], set()) for par in alt.split("; "))
        except IndexError:
            return False
    if not ok(alt_ok) or sum(ok(x) for x in a) != 1:
        return None
    p = [f"{rot}: verifique cada par da alternativa ({g}):"] + [f"  {par} ✔" for par in alt_ok.split("; ")]
    outros = []
    for i, alt in enumerate(a):
        l = "ABCDE"[i]
        if l == g:
            continue
        for par in alt.split("; "):
            x, y = par.split(" – ", 1)
            if y not in certo.get(x, set()):
                outros.append(f"• ({l}) erra em “{par}”: o correto é {x} – {sorted(certo[x])[0]}.")
                break
    return montar_texto(p, a, g, outros)


def _par_ou_assoc(tabela, ip, ir, e, a, g, rot_item, rot_resp, pares=None):
    if " – " in a[0] and "; " in a[0]:
        return _assoc(pares or [(x[0], x[1]) for x in tabela], e, a, g)
    return _pareada(tabela, ip, ir, e, a, g, rot_item, rot_resp)


@resolvedor("b_organela")
def _(e, a, g):
    return _par_ou_assoc(T.ORGANELAS, 0, 1, e, a, g, "a estrutura", "função")


@resolvedor("b_doenca")
def _(e, a, g):
    if " – " in a[0]:
        return _assoc([(d[0], d[2]) for d in T.DOENCAS], e, a, g)
    d = next(x for x in T.DOENCAS if f"como {x[0]} é" in e)
    if not confere(a, g, d[1]):
        return None
    return montar_texto([f"A {d[0]} é causada por {d[1]} e transmitida por {d[2]}."], a, g)


@resolvedor("b_bioma")
def _(e, a, g):
    return _pareada(T.BIOMAS, 1, 0, e, a, g, "a característica", "bioma")


@resolvedor("b_dna")
def _(e, a, g):
    s = re.search(r"bases ([ATCG](?:-[ATCG])+)", e).group(1).split("-"); dna = "fita complementar de DNA" in e
    tab = T2.COMP if dna else T2.COMP_RNA; corr = "-".join(tab[c] for c in s)
    if not confere(a, g, corr):
        return None
    regra = "A↔T e C↔G (pareamento do DNA)" if dna else "A→U, T→A, C→G, G→C (no RNA, a uracila substitui a timina)"
    return montar_texto([f"Regra de complementaridade: {regra}.",
                         "Base a base: " + ", ".join(f"{c}→{tab[c]}" for c in s) + ".", f"Sequência: {corr}."], a, g,
                        erros(a, g, [("-".join(T2.COMP_RNA[c] for c in s) if dna else "-".join(T2.COMP[c] for c in s),
                                      "usou a regra do RNA (com U) para DNA, ou vice-versa."), ("-".join(s), "repetiu a fita original.")]))


@resolvedor("b_chargaff")
def _(e, a, g):
    x = int(nums(e)[0]); base = re.search(r"são de (\w+)\.", e).group(1); alvo = re.search(r"porcentagem de (\w+)", e).group(1)
    par = {"adenina": "timina", "timina": "adenina", "citosina": "guanina", "guanina": "citosina"}
    res = x if par[base] == alvo else 50 - x
    if not confere(a, g, f"{res}%"):
        return None
    return montar_texto(["Regra de Chargaff: na dupla-hélice, %A = %T e %C = %G, e A + T + C + G = 100%.",
                         f"{base} = {x}% ⇒ {par[base]} = {x}%; juntas somam {2 * x}%.",
                         f"As outras duas bases dividem igualmente os {100 - 2 * x}% restantes: {50 - x}% cada.",
                         f"Logo, {alvo} = {res}%."], a, g,
                        erros(a, g, [(f"{100 - x}%", "subtraiu apenas a base dada de 100%, esquecendo sua complementar.")]))


@resolvedor("b_divisao")
def _(e, a, g):
    n2 = int(nums(e)[0]); mit = "mitose" in e; res = n2 if mit else n2 // 2
    if not confere(a, g, f"{res} cromossomos"):
        return None
    return montar_texto([("A mitose produz células-filhas geneticamente iguais à célula-mãe: mantém o número de cromossomos (2n → 2n)." if mit else
                          "A meiose reduz o número de cromossomos à metade, formando gametas haploides (2n → n)."),
                         f"2n = {n2} ⇒ {'cada célula-filha tem' if mit else 'cada gameta tem n ='} {res} cromossomos."], a, g)


@resolvedor("b_sangue")
def _(e, a, g):
    d = re.search(r"tipo (AB|A|B|O) pode", e).group(1); pode = sorted(T2.SANGUE[d])
    corr = "A, B, AB e O" if len(pode) == 4 else ", ".join(pode)
    if not confere(a, g, corr):
        return None
    return montar_texto(["Na transfusão, importa se o RECEPTOR tem anticorpos contra os antígenos das hemácias do doador.",
                         {"O": "Hemácias O não têm antígenos A nem B ⇒ podem ser doadas a A, B, AB e O (doador universal).",
                          "A": "Hemácias A têm antígeno A ⇒ só receptores sem anti-A: tipos A e AB.",
                          "B": "Hemácias B têm antígeno B ⇒ só receptores sem anti-B: tipos B e AB.",
                          "AB": "Hemácias AB têm antígenos A e B ⇒ só receptores AB (que não têm anti-A nem anti-B)."}[d]], a, g)


@resolvedor("b_vitamina")
def _(e, a, g):
    return _par_ou_assoc(T2.VITAMINAS, 0, 1, e, a, g, "o nutriente", "função principal")


# ======================================================================= HUMANAS
@resolvedor("h_periodo")
def _(e, a, g):
    ev = next(x for x in T.EVENTOS if f"“{x[0]}”" in e)
    if not confere(a, g, ev[2]):
        return None
    return montar_texto([f"{ev[0]} ocorreu em {ev[1]}.",
                         "Períodos: Colônia (1500–1822), Império (1822–1889), Primeira República (1889–1930), Era Vargas (1930–1945), "
                         "República Democrática (1946–1964), Ditadura Militar (1964–1985) e Nova República (desde 1985).",
                         f"Logo, o fato pertence ao período: {ev[2]}."], a, g)


@resolvedor("h_ordem")
def _(e, a, g):
    datas = {x[0]: x[1] for x in T.EVENTOS} | dict(T.EVENTOS_GERAIS)
    ok = a["ABCDE".index(g)].split(" → ")
    if any(x not in datas for x in ok) or [datas[x] for x in ok] != sorted(datas[x] for x in ok):
        return None
    return montar_texto(["Datas dos acontecimentos:"] + [f"  {x}: {datas[x]}" for x in ok] +
                        ["Ordenando do mais antigo para o mais recente: " + " → ".join(ok) + "."], a, g)


@resolvedor("h_seculo")
def _(e, a, g):
    nome = re.search(r"“(.+)”", e).group(1)
    datas = {x[0]: x[1] for x in T.EVENTOS} | dict(T.EVENTOS_GERAIS); ano = datas.get(nome)
    if ano is None or not confere(a, g, T.seculo(ano)):
        return None
    return montar_texto([f"{nome}: {ano}.", "Século = (ano − 1) ÷ 100, parte inteira, + 1 (o século I vai do ano 1 ao 100).",
                         f"({ano} − 1) ÷ 100 = {(ano - 1) // 100},… ⇒ {(ano - 1) // 100 + 1}º século → {T.seculo(ano)}.",
                         f"Atenção: os anos {ano // 100 * 100 + 1 if ano % 100 else ano - 99} a {(ano - 1) // 100 * 100 + 100} formam esse século (não confunda com o número que inicia o ano)."], a, g)


@resolvedor("h_presidente")
def _(e, a, g):
    return _pareada(T2.PRESIDENTES, 0, 1, e, a, g, "o presidente", "período")


@resolvedor("h_revolta")
def _(e, a, g):
    return _par_ou_assoc(T2.REVOLTAS, 0, 1, e, a, g, "o movimento", "período")


@resolvedor("g_capital")
def _(e, a, g):
    if " – " in a[0]:
        return _assoc([(x[0], x[1]) for x in T.ESTADOS], e, a, g)
    return _pareada(T.ESTADOS, 0, 1, e, a, g, "o estado", "capital")


@resolvedor("g_regiao")
def _(e, a, g):
    est = next(x for x in T.ESTADOS if f"de(o) {x[0]} pertence" in e)
    if not confere(a, g, est[2]):
        return None
    viz = [x[0] for x in T.ESTADOS if x[2] == est[2] and x != est]
    return montar_texto([f"{est[0]} (capital: {est[1]}) faz parte da região {est[2]}, ao lado de {', '.join(viz)}."], a, g)


@resolvedor("g_fuso")
def _(e, a, g):
    h = int(re.search(r"Quando são (\d+) h", e).group(1)); c = next(x for x in T.CIDADES_FUSO if x[0] in e)
    off = c[1]; alvo = (h + (off + 3)) % 24
    fmt = lambda x: f"{int(x)} h" + (f" {int(round((x % 1) * 60))} min" if x % 1 else "")
    if not confere(a, g, fmt(alvo)):
        return None
    dif = off + 3
    return montar_texto([f"Brasília está em UTC−3 e {c[0]} em UTC{'+' if off >= 0 else '−'}{br(abs(off), 1)}.",
                         f"Diferença: ({br(off, 1)}) − (−3) = {br(dif, 1)} h ({'adiantado' if dif > 0 else 'atrasado'} em relação a Brasília).",
                         f"{h} h {'+' if dif >= 0 else '−'} {br(abs(dif), 1)} h = {fmt(alvo)} (ajustando para o intervalo de 0 a 24 h)."], a, g,
                        erros(a, g, [(fmt((h - dif) % 24), "aplicou a diferença no sentido contrário.")]))


@resolvedor("g_densidade")
def _(e, a, g):
    pop, area = nums(e)[0], nums(e.split("área de")[1])[0]
    if not confere(a, g, f"{br(pop / area, 1)} hab./km²"):
        return None
    return montar_texto(["Densidade demográfica = população ÷ área.", f"D = {br(pop)} hab. ÷ {br(area)} km² ≈ {br(pop / area, 1)} hab./km²."], a, g,
                        erros(a, g, [(f"{br(area / pop * 1000, 1)} hab./km²", "dividiu a área pela população.")]))


@resolvedor("g_clima")
def _(e, a, g):
    return _pareada(T.CLIMAS, 0, 1, e, a, g, "o clima", "característica")


@resolvedor("g_escala_inversa")
def _(e, a, g):
    cm, km = nums(e)[0], nums(e.split("representam")[1])[0]; esc = km * 100000 / cm
    if not confere(a, g, f"1 : {br(esc)}"):
        return None
    return montar_texto(["Escala = distância no mapa : distância real, nas MESMAS unidades.",
                         f"{br(km)} km = {br(km * 100000)} cm.", f"{br(cm)} cm : {br(km * 100000)} cm ⇒ 1 : {br(km * 100000)} ÷ {br(cm)} = 1 : {br(esc)}."], a, g)


@resolvedor("g_amplitude")
def _(e, a, g):
    mx = nb(re.search(r"foi de (" + NUM + r") °C", e).group(1)); mn = nb(re.search(r"mínima, de (" + NUM + r") °C", e).group(1))
    if not confere(a, g, f"{br(mx - mn)} °C"):
        return None
    return montar_texto(["Amplitude térmica = temperatura máxima − temperatura mínima.",
                         f"A = {br(mx)} − ({br(mn)}) = {br(mx - mn)} °C."], a, g,
                        erros(a, g, [(f"{br(mx + mn)} °C", "somou as temperaturas.")]))


@resolvedor("g_organismo")
def _(e, a, g):
    return _par_ou_assoc(T2.ORGANISMOS, 0, 1, e, a, g, "o organismo", "finalidade")


@resolvedor("fi_conceito")
def _(e, a, g):
    return _par_ou_assoc(T.FILOSOFOS, 0, 1, e, a, g, "o pensador", "ideia central")


@resolvedor("fi_escola")
def _(e, a, g):
    return _par_ou_assoc(T2.ESCOLAS_FILO, 1, 0, e, a, g, "a ideia", "corrente")


@resolvedor("so_conceito")
def _(e, a, g):
    return _par_ou_assoc(T.SOCIOLOGOS, 1, 0, e, a, g, "o conceito/obra", "autor")


@resolvedor("so_conceito2")
def _(e, a, g):
    return _par_ou_assoc(T2.CONCEITOS_SOC, 1, 0, e, a, g, "a definição", "conceito")


# ======================================================================= LINGUAGENS
@resolvedor("p_conectivo")
def _(e, a, g):
    return _pareada(T.CONECTIVOS, 0, 1, e, a, g, "o conectivo", "relação de sentido")


@resolvedor("p_conectivos_assoc")
def _(e, a, g):
    return _assoc(T.CONECTIVOS, e, a, g)


@resolvedor("p_figura")
def _(e, a, g):
    return _pareada(T.FIGURAS, 0, 1, e, a, g, "o enunciado", "figura de linguagem")


@resolvedor("p_figuras_assoc")
def _(e, a, g):
    return _assoc(T.FIGURAS, e, a, g)


@resolvedor("p_funcao")
def _(e, a, g):
    return _par_ou_assoc(T.FUNCOES, 1, 0, e, a, g, "o objetivo de", "função da linguagem")


@resolvedor("p_lacuna")
def _(e, a, g):
    rel = re.search(r"relação de (\w+):", e).group(1); corr = a["ABCDE".index(g)]
    if corr not in T.CONECT_REL.get(rel, []):
        return None
    frase = re.search(r"“(.+)”", e).group(1)
    outros = []
    for i, alt in enumerate(a):
        if "ABCDE"[i] != g:
            r2 = next((k for k, v in T.CONECT_REL.items() if alt in v), None)
            if r2:
                outros.append(f"• ({'ABCDE'[i]}) “{alt}” expressa {r2}, não {rel}.")
    return montar_texto([f"A frase pede um conectivo de {rel}.", f"“{corr}” estabelece {rel}: “{frase.replace('___', corr)}”."], a, g, outros)


@resolvedor("p_classe")
def _(e, a, g):
    if " – " in a[0]:
        return _assoc(T2.CLASSES, e, a, g)
    return _pareada(T2.CLASSES, 0, 1, e, a, g, "a palavra", "classe")


@resolvedor("p_variacao")
def _(e, a, g):
    return _pareada(T2.VARIACAO, 0, 1, e, a, g, "o enunciado", "tipo de variação")


@resolvedor("l_autor")
def _(e, a, g):
    o = next(x for x in T.OBRAS if f"“{x[0]}”" in e)
    if not confere(a, g, o[1]):
        return None
    return montar_texto([f"“{o[0]}” é de {o[1]} ({o[2]})."], a, g)


@resolvedor("l_escola")
def _(e, a, g):
    if " – " in a[0]:
        return _assoc([(x[0], x[1]) for x in T.OBRAS], e, a, g)
    o = next(x for x in T.OBRAS if f"“{x[0]}”" in e)
    if not confere(a, g, o[2]):
        return None
    return montar_texto([f"“{o[0]}”, de {o[1]}, pertence ao {o[2]}."], a, g)


@resolvedor("l_obras2")
def _(e, a, g):
    o = next(x for x in T2.OBRAS2 if f"“{x[0]}”" in e)
    corr = o[1] if "autoria" in e else o[2]
    if not confere(a, g, corr):
        return None
    return montar_texto([f"“{o[0]}” é de {o[1]} e está ligada ao {o[2]}."], a, g)


@resolvedor("e_ingles", "e_ingles_assoc")
def _(e, a, g):
    if " – " in a[0]:
        return _assoc(T.FALSOS_EN, e, a, g, "Tradução correta")
    if "Qual palavra inglesa" in e:
        return _pareada(T.FALSOS_EN, 1, 0, e, a, g, "o sentido", "palavra inglesa")
    return _pareada(T.FALSOS_EN, 0, 1, e, a, g, "a palavra", "tradução",
                    "Atenção aos falsos cognatos: palavras parecidas com o português, mas de sentido diferente.")


@resolvedor("e_espanhol", "e_espanhol_assoc")
def _(e, a, g):
    if " – " in a[0]:
        return _assoc(T.FALSOS_ES, e, a, g, "Tradução correta")
    if "Qual palavra espanhola" in e:
        return _pareada(T.FALSOS_ES, 1, 0, e, a, g, "o sentido", "palavra espanhola")
    return _pareada(T.FALSOS_ES, 0, 1, e, a, g, "a palavra", "significado",
                    "Heterossemânticos: palavras iguais ou parecidas em português e espanhol, com significados diferentes.")


@resolvedor("e_irregulares")
def _(e, a, g):
    v = re.search(r"“to (\w+)”", e).group(1); p = dict(T2.VERBOS_EN)[v]
    if not confere(a, g, p):
        return None
    return montar_texto([f"“To {v}” é verbo irregular: o simple past não segue a regra do -ed.", f"{v} → {p} (ex.: “Yesterday I {p}…”)."], a, g,
                        erros(a, g, [(v + "ed", "aplicou a regra dos verbos regulares."), (v + "ing", "é a forma -ing (gerúndio)."), (v + "s", "é o presente na 3ª pessoa.")]))


@resolvedor("a_mov")
def _(e, a, g):
    if " – " in a[0]:
        return _assoc([(x[0], x[2]) for x in T.MOVIMENTOS], e, a, g)
    return _pareada(T.MOVIMENTOS, 1, 0, e, a, g, "a característica", "movimento")


@resolvedor("a_artista")
def _(e, a, g):
    return _pareada(T.MOVIMENTOS, 2, 0, e, a, g, "o(a) artista", "movimento")


@resolvedor("a_caract_assoc")
def _(e, a, g):
    return _assoc([(x[0], x[1]) for x in T.MOVIMENTOS], e, a, g)


@resolvedor("a_instrumento")
def _(e, a, g):
    return _par_ou_assoc(T2.INSTRUMENTOS, 0, 1, e, a, g, "o instrumento", "classificação")


@resolvedor("a_manifestacao")
def _(e, a, g):
    return _pareada(T2.MANIFESTACOES, 0, 1, e, a, g, "a manifestação", "lugar")


@resolvedor("ef_esporte")
def _(e, a, g):
    return _pareada(T.ESPORTES, 0, 1, e, a, g, "o esporte", "atletas por equipe")


@resolvedor("ef_esporte_assoc")
def _(e, a, g):
    return _assoc([(x, f"{n} atletas") for x, n in T.ESPORTES], e, a, g)


@resolvedor("ef_capacidade")
def _(e, a, g):
    return _pareada(T2.CAPACIDADES, 0, 1, e, a, g, "a prova", "capacidade predominante")


@resolvedor("ef_imc", "ef_imc2")
def _(e, a, g):
    mm = re.search(r"(" + NUM + r") kg", e); m = nb(mm.group(1)); h = nb(re.search(r"(" + NUM + r") m", e[mm.end():]).group(1))
    imc = m / (h * h)
    if not confere(a, g, br(round(imc, 1), 1)):
        return None
    return montar_texto(["IMC = massa ÷ altura².", f"altura² = {br(h, 2)}² = {br(h * h, 4)} m².",
                         f"IMC = {br(m, 1)} ÷ {br(h * h, 4)} ≈ {br(round(imc, 1), 1)} kg/m²."], a, g,
                        erros(a, g, [(br(round(m / h, 1), 1), "dividiu pela altura sem elevar ao quadrado.")]))


@resolvedor("ef_fcmax")
def _(e, a, g):
    idade = int(nums(e.split("pessoa de")[1])[0]); pct = int(nums(e.split("treinar a")[1])[0])
    fc = 220 - idade; alvo = round(fc * pct / 100)
    if not confere(a, g, f"{alvo} bpm"):
        return None
    return montar_texto([f"1) FCmáx = 220 − {idade} = {fc} bpm.", f"2) {pct}% de {fc} = {br(pct / 100, 2)} × {fc} ≈ {alvo} bpm."], a, g,
                        erros(a, g, [(f"{fc} bpm", "é a frequência máxima, não a de treino."), (f"{round(220 * pct / 100)} bpm", "esqueceu de descontar a idade.")]))


@resolvedor("t_termo")
def _(e, a, g):
    return _par_ou_assoc(T.TERMOS_TI, 0, 1, e, a, g, "o termo", "significado")


@resolvedor("t_funcoes")
def _(e, a, g):
    return _par_ou_assoc(T2.TEC_FUNCOES, 1, 0, e, a, g, "a função", "recurso")


@resolvedor("q_funcao_org")
def _(e, a, g):
    return _par_ou_assoc(T2.FUNCOES_ORG, 0, 1, e, a, g, "a fórmula", "função orgânica")


# ======================================================================= API
def resolver(modelo: str, enunciado: str, alternativas: list[str], gabarito: str) -> str | None:
    f = R.get(modelo)
    if not f:
        return None
    try:
        return f(enunciado, alternativas, gabarito)
    except (AttributeError, IndexError, ValueError, KeyError, StopIteration, ZeroDivisionError, TypeError):
        return None


def resolver_certo_errado(modelo: str, enunciado: str, gabarito_ce: str) -> str | None:
    """Item C/E derivado: o enunciado original + 'A resposta correta é: X.'"""
    m = re.search(r"^(.*)\n\nJulgue o item a seguir, relativo à situação apresentada\.\nA resposta correta é: (.*)\.$", enunciado, re.S)
    if not m:
        return None
    base, proposta = m.group(1), m.group(2)
    return {"base": base, "proposta": proposta}
