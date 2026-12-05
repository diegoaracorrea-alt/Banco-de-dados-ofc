"""Geração em massa, custo zero: modelos parametrizados + tabelas de fatos.

Garantias:
- gabarito calculado pelo código (exatas) ou tirado de uma tabela de fatos conferida (humanas/linguagens);
- 5 alternativas distintas, uma correta; alternativas numéricas em ordem crescente;
- deduplicação pelo texto normalizado do enunciado + resposta correta.
Limitação assumida: questões repetitivas em estrutura (mesmo modelo, números diferentes).
"""
from __future__ import annotations

import hashlib
import math
import random
import re
from fractions import Fraction

# ======================================================================= núcleo
GERADORES: list[tuple[str, str, str, str, callable]] = []  # (disciplina, assunto, subassunto, dificuldade, função)


def modelo(disc, assunto, sub, dif="medio"):
    def deco(f):
        GERADORES.append((disc, assunto, sub, dif, f))
        return f
    return deco


def br(x, casas=2):
    """Número no formato brasileiro."""
    if isinstance(x, Fraction):
        return f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)
    if abs(x - round(x)) < 1e-9 and casas >= 0:
        s = f"{int(round(x)):,}".replace(",", " ")
        return s
    s = f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", " ")
    return s


def num(s):
    """Valor numérico do início da alternativa (aceita 'R$ ', espaço de milhar e vírgula decimal)."""
    m = re.match(r"^(?:R\$\s)?([-−]?)(\d{1,3}(?:\s\d{3})*|\d+)(?:,(\d+))?", s)
    v = float(m.group(2).replace(" ", "") + ("." + m.group(3) if m.group(3) else ""))
    return -v if m.group(1) else v


def brl(x):
    return "R$ " + f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", " ")


def montar(enunciado, correta, distratores, numerica=None, rnd=None):
    """Devolve (enunciado, alternativas[5], letra) ou None se não houver 4 distratores distintos."""
    vistos = {str(correta)}
    ds = []
    zero = re.compile(r"^(R\$ )?0(,0+)?( |$)")
    for d in distratores:
        if zero.match(str(d)) and not zero.match(str(correta)):
            continue  # distrator "0,00" denuncia a resposta
        if str(d) not in vistos:
            vistos.add(str(d))
            ds.append(d)
        if len(ds) == 4:
            break
    if len(ds) < 4:
        return None
    alts = [correta] + ds
    if numerica:
        alts.sort(key=numerica)
    else:
        rnd.shuffle(alts)
    return enunciado, [str(a) for a in alts], "ABCDE"[alts.index(correta)]


def perturbar(v, rnd, fatores=(0.5, 2, 1.5, 0.75, 1.25, 10, 0.1, 1.1, 0.9)):
    return [v * f for f in rnd.sample(fatores, len(fatores))]


NOMES = ["Ana", "Bruno", "Carla", "Diego", "Eduarda", "Felipe", "Gabriela", "Heitor", "Isabela", "João",
         "Larissa", "Marcos", "Natália", "Otávio", "Paula", "Rafael", "Sofia", "Tiago", "Vitória", "Yuri"]
LOJAS = ["uma papelaria", "uma loja de roupas", "um mercado", "uma farmácia", "uma livraria", "uma loja de eletrônicos"]

# ======================================================================= MATEMÁTICA
@modelo("matematica", "aritmetica", "porcentagem", "facil")
def m_desconto(r):
    p = r.choice(range(40, 2001, 10)); d = r.choice([5, 10, 12, 15, 20, 25, 30, 40])
    c = p * (1 - d / 100)
    return montar(f"Em {r.choice(LOJAS)}, um produto que custava R$ {br(p)},00 foi vendido com desconto de {d}%. "
                  f"O valor pago pelo produto foi de", brl(c),
                  [brl(x) for x in (p * d / 100, p - d, p * (1 + d / 100), c - p * 0.05, c + p * 0.05)],
                  numerica=lambda s: float(s.split()[-1].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("matematica", "aritmetica", "porcentagem", "medio")
def m_aumentos_sucessivos(r):
    a, b = r.choice([10, 20, 25, 30, 50]), r.choice([10, 20, 25, 30, 50])
    tot = round(((1 + a / 100) * (1 + b / 100) - 1) * 100, 2)
    return montar(f"O preço de um serviço sofreu dois reajustes sucessivos: primeiro de {a}% e depois de {b}%. "
                  f"O aumento total acumulado foi de", f"{br(tot)}%",
                  [f"{br(x)}%" for x in (a + b, a * b / 100, tot + 5, tot - 5, max(a, b), round(tot / 2, 2))],
                  numerica=lambda s: float(s[:-1].replace(",", ".").replace(" ", "")), rnd=r)


@modelo("matematica", "aritmetica", "juros", "medio")
def m_juros_simples(r):
    c = r.choice(range(500, 20001, 500)); i = r.choice([1, 1.5, 2, 2.5, 3, 4, 5]); t = r.choice(range(2, 25))
    j = c * i / 100 * t
    f = brl
    return montar(f"Uma pessoa aplicou R$ {br(c)},00 a juros simples de {br(i, 1)}% ao mês durante {t} meses. "
                  f"O valor dos juros obtidos ao final do período foi de", f(j),
                  [f(x) for x in (c * i / 100, j + c, j / 2, j * 2, c * ((1 + i / 100) ** t - 1))],
                  numerica=lambda s: float(s[3:].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("matematica", "aritmetica", "razao_e_proporcao", "facil")
def m_regra_de_tres(r):
    a = r.choice(range(2, 13)); p = r.choice(range(30, 301, 10)) * a; b = r.choice([x for x in range(2, 20) if x != a])
    res = p // a * b
    return montar(f"Uma máquina produz {br(p)} peças em {a} horas, em ritmo constante. "
                  f"Quantas peças ela produz em {b} horas?", br(res),
                  [br(x) for x in (p * a // b if b else 0, p + b, res + p // a, res - p // a, p * b)],
                  numerica=lambda s: int(s.replace(" ", "")), rnd=r)


@modelo("matematica", "aritmetica", "razao_e_proporcao", "medio")
def m_regra_de_tres_inversa(r):
    t, d = r.choice([2, 3, 4, 5, 6, 8, 10, 12]), r.choice([10, 12, 15, 18, 20, 24, 30, 36, 40, 60])
    t2 = r.choice([x for x in [2, 3, 4, 5, 6, 8, 10, 12, 15, 20] if x != t and t * d % x == 0])
    res = t * d // t2
    return montar(f"{t} pedreiros constroem um muro em {d} dias. Mantido o mesmo ritmo de trabalho, "
                  f"{t2} pedreiros construiriam o mesmo muro em quantos dias?", f"{res} dias",
                  [f"{br(x, 1)} dias" for x in (d * t2 // t if d * t2 % t == 0 else res + 1, d, res + 2, res * 2, abs(res - 3) or 1, d + t2)],
                  numerica=num, rnd=r)


@modelo("matematica", "estatistica", "media_moda_mediana", "facil")
def m_media(r):
    ns = [r.choice(range(2, 11)) for _ in range(r.choice([4, 5]))]
    while sum(ns) % len(ns):
        ns[-1] = r.choice(range(2, 11))
    nome = r.choice(NOMES); m = sum(ns) // len(ns)
    return montar(f"Em um bimestre, {nome} obteve as notas {', '.join(map(str, ns[:-1]))} e {ns[-1]}. "
                  f"A média aritmética dessas notas é", br(m),
                  [br(x) for x in (sorted(ns)[len(ns) // 2], max(ns), min(ns), sum(ns), m + 1, m - 1)],
                  numerica=lambda s: float(s.replace(",", ".")), rnd=r)


@modelo("matematica", "estatistica", "media_moda_mediana", "medio")
def m_mediana(r):
    n = r.choice([5, 7, 9]); xs = sorted(r.sample(range(10, 100), n))
    emb = xs[:]; r.shuffle(emb); med = xs[n // 2]
    return montar(f"Os tempos, em minutos, que {n} estudantes levaram para resolver um simulado foram: "
                  f"{', '.join(map(str, emb))}. A mediana desses tempos é", f"{med} min",
                  [f"{x} min" for x in (emb[n // 2], round(sum(xs) / n), xs[n // 2 - 1], xs[n // 2 + 1], xs[0] + xs[-1] // 2)],
                  numerica=num, rnd=r)


@modelo("matematica", "funcoes", "funcao_afim", "facil")
def m_funcao_afim(r):
    fixo = r.choice(range(5, 61, 5)); var = r.choice([1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5]); x = r.choice(range(3, 41))
    v = fixo + var * x; f = brl
    serv = r.choice(["uma academia cobra uma taxa de matrícula", "um estacionamento cobra uma tarifa de entrada",
                     "uma operadora cobra uma assinatura", "um buffet cobra uma taxa de reserva"])
    un = {"uma academia": "aula", "um estacionamento": "hora", "uma operadora": "gigabyte extra", "um buffet": "convidado"}
    u = next(v2 for k, v2 in un.items() if serv.startswith(k))
    return montar(f"Para seus clientes, {serv} de R$ {br(fixo)},00 mais R$ {br(var, 2)} por {u}. "
                  f"Quem consumir {x} unidades ({u}) pagará, no total,", f(v),
                  [f(y) for y in (var * x, fixo * x, (fixo + var) * x, v + var, v - var, fixo + x)],
                  numerica=lambda s: float(s[3:].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("matematica", "algebra", "equacoes_1o_grau", "medio")
def m_equacao(r):
    a = r.choice(range(2, 10)); x = r.choice(range(2, 40)); b = r.choice(range(-30, 31))
    c = a * x + b
    sinal = f"+ {b}" if b >= 0 else f"− {-b}"
    return montar(f"Qual é o valor de x que satisfaz a equação {a}x {sinal} = {c}?", str(x),
                  [str(v) for v in ((c + b) // a if (c + b) % a == 0 else x + 2, c - b, x + 1, x - 1, x + 3, -x)],
                  numerica=lambda s: float(s.replace(",", ".")), rnd=r)


@modelo("matematica", "geometria_plana", "areas", "facil")
def m_area_custo(r):
    a, b = r.choice(range(5, 41)), r.choice(range(5, 41)); p = r.choice([18, 25, 32, 40, 45, 55, 60, 75])
    area = a * b; custo = area * p; f = brl
    return montar(f"Um salão retangular mede {a} m por {b} m. O piso escolhido custa R$ {p},00 o metro quadrado. "
                  f"Desconsiderando perdas, o custo do piso para todo o salão é de", f(custo),
                  [f(y) for y in (2 * (a + b) * p, area * p // 2, area + p, custo + p * 10, custo * 2)],
                  numerica=lambda s: float(s[3:].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("matematica", "geometria_espacial", "volumes", "medio")
def m_volume(r):
    c, l, h = r.choice(range(2, 13)), r.choice(range(2, 9)), r.choice([0.5, 1, 1.2, 1.5, 1.8, 2])
    v = c * l * h * 1000
    return montar(f"Uma piscina tem formato de bloco retangular com {c} m de comprimento, {l} m de largura e "
                  f"{br(h, 1)} m de profundidade. A quantidade de água necessária para enchê-la completamente é de",
                  f"{br(v)} litros", [f"{br(x)} litros" for x in (c * l * h, v / 10, v * 10, 2 * (c * l + c * h + l * h) * 1000, v / 2)],
                  numerica=lambda s: float(s.split(" litros")[0].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("matematica", "geometria_plana", "teorema_de_pitagoras", "medio")
def m_pitagoras(r):
    a, b, c = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)])
    k = r.choice([1, 2, 3, 4, 5])
    a, b, c = a * k, b * k, c * k
    return montar(f"Uma escada está apoiada em uma parede vertical. O pé da escada está a {a} dm da parede e o topo "
                  f"toca a parede a {b} dm do chão, que é horizontal. O comprimento da escada é de", f"{c} dm",
                  [f"{x} dm" for x in (a + b, b - a, c * 2, c + k, c - k, b + 1)],
                  numerica=num, rnd=r)


@modelo("matematica", "sequencias", "progressao_aritmetica", "medio")
def m_pa(r):
    a1, d, n = r.choice(range(1, 50)), r.choice(range(2, 15)), r.choice(range(8, 41))
    an = a1 + (n - 1) * d
    return montar(f"Um atleta corre {a1} km na primeira semana de treino e aumenta {d} km a cada semana. "
                  f"Na {n}ª semana, ele correrá", f"{an} km",
                  [f"{x} km" for x in (a1 + n * d, a1 * n, an - d, an + d, d * n)],
                  numerica=num, rnd=r)


@modelo("matematica", "sequencias", "progressao_geometrica", "medio")
def m_pg(r):
    a1, q, n = r.choice([1, 2, 3, 5, 10, 50, 100]), r.choice([2, 3]), r.choice(range(4, 10))
    an = a1 * q ** (n - 1)
    return montar(f"Uma cultura de bactérias começa com {a1} mil células e, a cada hora, a quantidade fica "
                  f"multiplicada por {q}. Após o início, na {n}ª contagem horária (considerando a inicial como a 1ª), "
                  f"haverá", f"{br(an)} mil células",
                  [f"{br(x)} mil células" for x in (a1 * q ** n, a1 * q * n, an // q, a1 + q * (n - 1), an * 2 if q == 3 else an * 3)],
                  numerica=lambda s: float(s.split(" mil")[0].replace(" ", "")), rnd=r)


@modelo("matematica", "probabilidade_e_combinatoria", "probabilidade", "facil")
def m_prob_urna(r):
    a, b, c = r.choice(range(2, 15)), r.choice(range(2, 15)), r.choice(range(2, 15))
    cor = r.choice(["azuis", "vermelhas", "verdes"]); qt = {"azuis": a, "vermelhas": b, "verdes": c}[cor]
    tot = a + b + c; fr = Fraction(qt, tot)
    return montar(f"Uma urna contém {a} bolas azuis, {b} vermelhas e {c} verdes, idênticas exceto pela cor. "
                  f"Retirando-se uma bola ao acaso, a probabilidade de ela ser {cor[:-1]} é",
                  br(fr), [br(x) for x in (Fraction(qt, tot - qt) if tot - qt else Fraction(1, 2), Fraction(1, 3),
                                           Fraction(tot - qt, tot), Fraction(qt, tot + 1), Fraction(1, tot), Fraction(qt + 1, tot))],
                  numerica=lambda s: float(Fraction(s)), rnd=r)


@modelo("matematica", "probabilidade_e_combinatoria", "combinacoes", "medio")
def m_comb(r):
    n, k = r.choice(range(5, 16)), r.choice([2, 3, 4])
    if k >= n:
        return None
    res = math.comb(n, k)
    return montar(f"Uma escola tem {n} estudantes inscritos para formar uma comissão de {k} membros, sem cargos "
                  f"distintos. O número de comissões diferentes que podem ser formadas é", br(res),
                  [br(x) for x in (math.perm(n, k), n * k, n ** k, res + n, math.comb(n, k - 1))],
                  numerica=lambda s: int(s.replace(" ", "")), rnd=r)


@modelo("matematica", "grandezas_e_medidas", "escalas", "facil")
def m_escala(r):
    e = r.choice([1000, 2000, 5000, 10000, 20000, 25000, 50000, 100000, 250000, 500000]); cm = r.choice(range(2, 31))
    km = cm * e / 100000
    f = lambda x: f"{br(x, 2) if x % 1 else br(x)} km"
    return montar(f"Em um mapa de escala 1 : {br(e)}, a distância entre duas cidades mede {cm} cm. "
                  f"A distância real entre elas é de", f(km), [f(x) for x in (km * 10, km / 10, km * 100, km / 100, cm * e / 1000)],
                  numerica=num, rnd=r)


@modelo("matematica", "grandezas_e_medidas", "velocidade_e_vazao", "medio")
def m_vazao(r):
    v, q = r.choice(range(1000, 30001, 500)), r.choice([5, 10, 12, 15, 20, 25, 40, 50])
    if v % q:
        return None
    t = v // q
    h, mi = divmod(t, 60)
    f = lambda m: f"{m // 60} h {m % 60} min" if m >= 60 else f"{m} min"
    return montar(f"Uma torneira despeja {q} litros de água por minuto em um reservatório vazio de {br(v)} litros. "
                  f"O tempo necessário para enchê-lo é de", f(t),
                  [f(x) for x in (t // 2, t * 2, t + 30, max(1, t - 30), int(v / q / 60) if v / q / 60 >= 1 else t + 15)],
                  numerica=lambda s: sum(int(p) * (60 if u == "h" else 1) for p, u in re.findall(r"(\d+) (h|min)", s)), rnd=r)


# ======================================================================= FÍSICA
@modelo("fisica", "mecanica", "cinematica", "facil")
def f_vm(r):
    d, t = r.choice(range(60, 901, 30)), r.choice([0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6])
    v = d / t
    if v % 1 or not 30 <= v <= 110:
        return None
    return montar(f"Um ônibus percorreu {d} km em {br(t, 1)} h. Sua velocidade média nesse percurso foi de", f"{br(v)} km/h",
                  [f"{br(x, 1)} km/h" for x in (d * t, v / 2, v * 2, v / 3.6, d - t)],
                  numerica=num, rnd=r)


@modelo("fisica", "mecanica", "cinematica", "medio")
def f_torricelli(r):
    v = r.choice([36, 54, 72, 90, 108, 126, 144]); a = r.choice([2, 2.5, 4, 5, 8, 10])
    vs = v / 3.6; d = vs ** 2 / (2 * a)
    if abs(d - round(d, 1)) > 1e-9:
        return None
    return montar(f"Um veículo a {v} km/h freia com desaceleração constante de {br(a, 1)} m/s² até parar. "
                  f"A distância percorrida durante a frenagem é de", f"{br(d, 1)} m",
                  [f"{br(x, 1)} m" for x in (vs ** 2 / a, v ** 2 / (2 * a), d / 2, vs / a, d * 3.6)],
                  numerica=num, rnd=r)


@modelo("fisica", "mecanica", "dinamica", "facil")
def f_newton(r):
    m, a = r.choice(range(2, 2001, 2)), r.choice([0.5, 1, 1.5, 2, 2.5, 3, 4, 5])
    F = m * a
    return montar(f"Um corpo de massa {br(m)} kg adquire aceleração de {br(a, 1)} m/s² sob ação de uma força resultante. "
                  f"A intensidade dessa força é de", f"{br(F, 1)} N", [f"{br(x, 1)} N" for x in (m / a, m + a, F * 10, F / 2, m * 10)],
                  numerica=lambda s: float(s.split(" N")[0].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("fisica", "mecanica", "trabalho_e_energia", "medio")
def f_ec(r):
    m, v = r.choice(range(1, 2001, 50)), r.choice(range(2, 41, 2))
    e = m * v * v / 2
    return montar(f"Um objeto de massa {br(m)} kg move-se a {v} m/s. Sua energia cinética é de", f"{br(e)} J",
                  [f"{br(x)} J" for x in (m * v, m * v * v, m * v / 2, e / 2, e * 4)],
                  numerica=lambda s: float(s.split(" J")[0].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("fisica", "mecanica", "trabalho_e_energia", "facil")
def f_ep(r):
    m, h = r.choice(range(1, 201)), r.choice(range(2, 101))
    e = m * 10 * h
    return montar(f"Considere g = 10 m/s². Um corpo de {m} kg é elevado a {h} m de altura. O aumento de sua energia "
                  f"potencial gravitacional é de", f"{br(e)} J", [f"{br(x)} J" for x in (m * h, e / 2, e * 2, m * 10 + h, e + 10 * m)],
                  numerica=lambda s: float(s.split(" J")[0].replace(" ", "")), rnd=r)


@modelo("fisica", "eletricidade", "potencia_e_consumo", "medio")
def f_consumo(r):
    ap, p = r.choice([("um ferro de passar", 1000), ("um ferro de passar", 1200), ("um chuveiro", 4500), ("um chuveiro", 5500),
                      ("um chuveiro", 6000), ("um ar-condicionado", 1000), ("um ar-condicionado", 1500), ("um micro-ondas", 1200),
                      ("uma televisão", 100), ("uma televisão", 150), ("um computador", 200), ("um computador", 300),
                      ("uma geladeira", 150), ("um secador de cabelo", 2000)])
    h = r.choice([0.5, 1, 2, 3, 4, 5, 8]) if "chuveiro" not in ap else r.choice([0.25, 0.5, 1])
    d = r.choice([20, 30]); t = r.choice([0.6, 0.7, 0.8, 0.9, 1.0])
    kwh = p / 1000 * h * d; c = kwh * t; f = brl
    return montar(f"Em uma casa, {ap} de {br(p)} W fica ligado {br(h, 2)} h por dia durante {d} dias. Com tarifa de "
                  f"R$ {br(t, 2)} por kWh, o custo dessa energia é de", f(c),
                  [f(x) for x in (p * h * d * t, c / d, c * 2, kwh, c + t * 10)],
                  numerica=lambda s: float(s[3:].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("fisica", "eletricidade", "circuitos", "facil")
def f_ohm(r):
    R, i = r.choice([2, 4, 5, 10, 12, 20, 22, 50, 100, 110, 220]), r.choice([0.5, 1, 1.5, 2, 2.5, 3, 4, 5])
    U = R * i
    return montar(f"Um resistor de {R} Ω é percorrido por uma corrente elétrica de {br(i, 1)} A. "
                  f"A diferença de potencial entre seus terminais é de", f"{br(U, 1)} V",
                  [f"{br(x, 1)} V" for x in (R / i, i / R, R + i, U * 2, U / 2)],
                  numerica=lambda s: float(s.split(" V")[0].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("fisica", "eletricidade", "circuitos", "medio")
def f_serie_paralelo(r):
    a, b = r.choice([2, 3, 4, 6, 8, 10, 12, 15, 20, 30, 40, 60]), r.choice([2, 3, 4, 6, 8, 10, 12, 15, 20, 30, 40, 60])
    tipo = r.choice(["série", "paralelo"])
    eq = a + b if tipo == "série" else Fraction(a * b, a + b)
    if isinstance(eq, Fraction) and eq.denominator != 1:
        return None
    eq = int(eq)
    return montar(f"Dois resistores, de {a} Ω e {b} Ω, são associados em {tipo}. A resistência equivalente da "
                  f"associação é de", f"{eq} Ω",
                  [f"{x} Ω" for x in ((a * b // (a + b)) if tipo == "série" else a + b, a * b, abs(a - b) or 1, (a + b) // 2 or 1, max(a, b))],
                  numerica=num, rnd=r)


@modelo("fisica", "termologia", "calorimetria", "medio")
def f_calor(r):
    m, dt = r.choice(range(100, 5001, 100)), r.choice(range(5, 81, 5))
    q = m * 1 * dt
    return montar(f"Considere o calor específico da água igual a 1 cal/(g·°C). Para aquecer {br(m)} g de água de "
                  f"20 °C a {20 + dt} °C, sem perdas, é necessário fornecer", f"{br(q)} cal",
                  [f"{br(x)} cal" for x in (m * (20 + dt), m / dt if m % dt == 0 else m * 20, q / 2, q * 2, m + dt)],
                  numerica=lambda s: float(s.split(" cal")[0].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("fisica", "mecanica", "hidrostatica", "facil")
def f_densidade(r):
    m, v = r.choice(range(20, 2001, 20)), r.choice([2, 4, 5, 8, 10, 20, 25, 40, 50, 100])
    d = m / v
    if not 0.5 <= d <= 22:
        return None
    return montar(f"Uma amostra de {br(m)} g de um material ocupa {v} cm³. A densidade desse material é de",
                  f"{br(d, 2)} g/cm³", [f"{br(x, 2)} g/cm³" for x in (v / m, m * v, d * 10, d / 10, m + v)],
                  numerica=num, rnd=r)


@modelo("fisica", "mecanica", "hidrostatica", "medio")
def f_pressao(r):
    F, A = r.choice(range(100, 10001, 100)), r.choice([0.01, 0.02, 0.05, 0.1, 0.2, 0.25, 0.5, 1, 2])
    p = F / A
    return montar(f"Uma força de {br(F)} N é distribuída uniformemente sobre uma área de {br(A, 2)} m². "
                  f"A pressão exercida é de", f"{br(p, 1)} Pa", [f"{br(x, 1)} Pa" for x in (F * A, A / F * 1e4, p / 10, p * 10, F + A)],
                  numerica=lambda s: float(s.split(" Pa")[0].replace(" ", "").replace(",", ".")), rnd=r)


@modelo("fisica", "ondulatoria", "ondas", "medio")
def f_onda(r):
    lam, f = r.choice([0.2, 0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 10]), r.choice([2, 5, 10, 20, 50, 100, 200, 340, 500])
    v = lam * f
    return montar(f"Uma onda periódica tem comprimento de onda de {br(lam, 1)} m e frequência de {f} Hz. "
                  f"Sua velocidade de propagação é de", f"{br(v, 1)} m/s",
                  [f"{br(x, 1)} m/s" for x in (f / lam, lam / f, v * 2, v / 2, lam + f)],
                  numerica=num, rnd=r)


# ======================================================================= QUÍMICA
MASSAS = {"H": 1, "C": 12, "N": 14, "O": 16, "Na": 23, "Mg": 24, "Al": 27, "S": 32, "Cl": 35.5, "K": 39, "Ca": 40, "Fe": 56}
COMPOSTOS = [("água", {"H": 2, "O": 1}, "H2O"), ("gás carbônico", {"C": 1, "O": 2}, "CO2"),
             ("cloreto de sódio", {"Na": 1, "Cl": 1}, "NaCl"), ("glicose", {"C": 6, "H": 12, "O": 6}, "C6H12O6"),
             ("amônia", {"N": 1, "H": 3}, "NH3"), ("metano", {"C": 1, "H": 4}, "CH4"),
             ("ácido sulfúrico", {"H": 2, "S": 1, "O": 4}, "H2SO4"), ("carbonato de cálcio", {"Ca": 1, "C": 1, "O": 3}, "CaCO3"),
             ("hidróxido de sódio", {"Na": 1, "O": 1, "H": 1}, "NaOH"), ("etanol", {"C": 2, "H": 6, "O": 1}, "C2H6O"),
             ("ácido clorídrico", {"H": 1, "Cl": 1}, "HCl"), ("óxido de cálcio", {"Ca": 1, "O": 1}, "CaO"),
             ("sacarose", {"C": 12, "H": 22, "O": 11}, "C12H22O11"), ("óxido de ferro(III)", {"Fe": 2, "O": 3}, "Fe2O3"),
             ("hidróxido de magnésio", {"Mg": 1, "O": 2, "H": 2}, "Mg(OH)2"), ("cloreto de potássio", {"K": 1, "Cl": 1}, "KCl")]


def massa_molar(comp):
    return sum(MASSAS[e] * n for e, n in comp.items())


def dados_massas(comp):
    return "; ".join(f"{e} = {br(MASSAS[e], 1)}" for e in comp) + "."


@modelo("quimica", "fisico_quimica", "estequiometria", "facil")
def q_massa_molar(r):
    nome, comp, f = r.choice(COMPOSTOS); M = massa_molar(comp)
    return montar(f"Dadas as massas atômicas (g/mol): {dados_massas(comp)} A massa molar do(a) {nome} ({f}) é de",
                  f"{br(M, 1)} g/mol", [f"{br(x, 1)} g/mol" for x in (sum(MASSAS[e] for e in comp), M + 16, M - 1, M * 2, M + 2)],
                  numerica=num, rnd=r)


@modelo("quimica", "fisico_quimica", "estequiometria", "medio")
def q_mols(r):
    nome, comp, f = r.choice(COMPOSTOS); M = massa_molar(comp); n = r.choice([0.1, 0.2, 0.25, 0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 10])
    m = M * n
    return montar(f"Dadas as massas atômicas (g/mol): {dados_massas(comp)} Uma amostra de {br(m, 2)} g de {nome} ({f}) "
                  f"contém quantos mols dessa substância?", f"{br(n, 2)} mol",
                  [f"{br(x, 2)} mol" for x in (m * M, n * 2, n / 2, n * 10, M / m if m else 1)],
                  numerica=num, rnd=r)


@modelo("quimica", "fisico_quimica", "solucoes", "facil")
def q_conc_comum(r):
    m, v = r.choice(range(2, 201, 2)), r.choice([0.1, 0.2, 0.25, 0.4, 0.5, 1, 2, 4])
    c = m / v
    return montar(f"Foram dissolvidos {m} g de um sal em água até completar {br(v, 2)} L de solução. "
                  f"A concentração comum dessa solução é de", f"{br(c, 2)} g/L",
                  [f"{br(x, 2)} g/L" for x in (m * v, v / m, c / 10, c * 10, m + v)],
                  numerica=num, rnd=r)


@modelo("quimica", "fisico_quimica", "solucoes", "medio")
def q_diluicao(r):
    c1, v1 = r.choice([0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6]), r.choice([50, 100, 150, 200, 250, 300, 400, 500])
    v2 = r.choice([x for x in [250, 500, 750, 1000, 1500, 2000] if x > v1])
    c2 = c1 * v1 / v2
    return montar(f"Um volume de {v1} mL de uma solução {br(c1, 1)} mol/L foi diluído com água até {br(v2)} mL. "
                  f"A concentração da solução final é de", f"{br(c2, 3)} mol/L",
                  [f"{br(x, 3)} mol/L" for x in (c1 * v2 / v1, c1, c1 * v1, c2 * 2, c2 / 2)],
                  numerica=num, rnd=r)


@modelo("quimica", "fisico_quimica", "ph_e_poh", "medio")
def q_ph(r):
    k = r.choice(range(1, 14)); tipo = r.choice(["H+", "OH-"])
    if tipo == "H+":
        ph = k; txt = f"[H⁺] = 1 × 10^{{-{k}}} mol/L"
    else:
        ph = 14 - k; txt = f"[OH⁻] = 1 × 10^{{-{k}}} mol/L"
    carac = "ácida" if ph < 7 else ("neutra" if ph == 7 else "básica")
    return montar(f"A 25 °C, uma solução aquosa apresenta {txt}. O pH dessa solução e seu caráter são, respectivamente,",
                  f"{ph} e {carac}",
                  [f"{x} e {c}" for x, c in ((14 - ph, carac), (ph, "básica" if carac != "básica" else "ácida"),
                                              (k if tipo == "OH-" else 14 - k, "ácida" if carac != "ácida" else "neutra"),
                                              (ph, "neutra" if carac != "neutra" else "ácida"), (7, "neutra" if ph != 7 else "ácida"))],
                  rnd=r)


@modelo("quimica", "fisico_quimica", "cinetica", "medio")
def q_meia_vida(r):
    m0, t, n = r.choice([16, 32, 64, 80, 100, 128, 160, 200, 256, 400, 800]), r.choice([2, 5, 8, 10, 12, 20, 30, 50]), r.choice([1, 2, 3, 4])
    m = m0 / 2 ** n
    return montar(f"Um radioisótopo tem meia-vida de {t} dias. Partindo de {m0} g, a massa que restará após "
                  f"{t * n} dias é de", f"{br(m, 2)} g",
                  [f"{br(x, 2)} g" for x in (m0 / (2 * n), m0 - m, m * 2, m / 2, m0 / n)],
                  numerica=num, rnd=r)


ELEMENTOS = [("Hidrogênio", "H", 1), ("Hélio", "He", 2), ("Lítio", "Li", 3), ("Carbono", "C", 6), ("Nitrogênio", "N", 7),
             ("Oxigênio", "O", 8), ("Flúor", "F", 9), ("Neônio", "Ne", 10), ("Sódio", "Na", 11), ("Magnésio", "Mg", 12),
             ("Alumínio", "Al", 13), ("Silício", "Si", 14), ("Fósforo", "P", 15), ("Enxofre", "S", 16), ("Cloro", "Cl", 17),
             ("Argônio", "Ar", 18), ("Potássio", "K", 19), ("Cálcio", "Ca", 20), ("Ferro", "Fe", 26), ("Cobre", "Cu", 29),
             ("Zinco", "Zn", 30), ("Prata", "Ag", 47), ("Estanho", "Sn", 50), ("Iodo", "I", 53), ("Ouro", "Au", 79),
             ("Mercúrio", "Hg", 80), ("Chumbo", "Pb", 82), ("Urânio", "U", 92)]


ISOTOPOS = {"H": [1, 2, 3], "He": [4], "Li": [7], "C": [12, 13, 14], "N": [14, 15], "O": [16, 17, 18], "F": [19], "Ne": [20, 22],
            "Na": [23], "Mg": [24, 25, 26], "Al": [27], "Si": [28], "P": [31], "S": [32, 34], "Cl": [35, 37], "Ar": [40],
            "K": [39, 40, 41], "Ca": [40, 42, 44], "Fe": [54, 56, 57], "Cu": [63, 65], "Zn": [64, 66, 68], "Ag": [107, 109],
            "Sn": [118, 120], "I": [127, 131], "Au": [197], "Hg": [200, 202], "Pb": [206, 207, 208], "U": [235, 238]}


@modelo("quimica", "quimica_geral", "atomistica", "facil")
def q_particulas(r):
    nome, s, z = r.choice(ELEMENTOS); a = r.choice(ISOTOPOS[s]); n_ = a - z
    pergunta = r.choice(["nêutrons", "prótons", "elétrons"])
    corr = {"nêutrons": n_, "prótons": z, "elétrons": z}[pergunta]
    return montar(f"Um átomo neutro de {nome.lower()} ({s}) tem número atômico {z} e número de massa {a}. "
                  f"O número de {pergunta} desse átomo é", str(corr),
                  [str(x) for x in (a, a + z, z if pergunta == "nêutrons" else n_, a - 1, z + 1, n_ + 1)],
                  numerica=lambda s2: int(s2), rnd=r)


@modelo("quimica", "quimica_geral", "tabela_periodica", "facil")
def q_simbolo(r):
    nome, s, z = r.choice(ELEMENTOS); outros = [e for e in ELEMENTOS if e[1] != s]
    if r.random() < 0.5:
        return montar(f"O símbolo químico do elemento {nome.lower()} é", s, [e[1] for e in r.sample(outros, 6)], rnd=r)
    return montar(f"O elemento químico de símbolo {s} é o", nome.lower(), [e[0].lower() for e in r.sample(outros, 6)], rnd=r)


# ======================================================================= BIOLOGIA
CRUZ = [("AA × aa", "Aa", Fraction(1), Fraction(0)), ("Aa × Aa", None, Fraction(3, 4), Fraction(1, 4)),
        ("Aa × aa", None, Fraction(1, 2), Fraction(1, 2)), ("AA × Aa", None, Fraction(1), Fraction(0))]


@modelo("biologia", "genetica", "leis_de_mendel", "medio")
def b_mendel(r):
    cruz, _, pdom, prec = r.choice(CRUZ)
    car = r.choice([("sementes amarelas", "sementes verdes", "ervilhas"), ("pelagem preta", "pelagem branca", "porquinhos-da-índia"),
                    ("flores roxas", "flores brancas", "plantas"), ("asas longas", "asas vestigiais", "moscas")])
    alvo = r.choice(["dominante", "recessivo"]); p = pdom if alvo == "dominante" else prec
    fen = car[0] if alvo == "dominante" else car[1]
    return montar(f"Em {car[2]}, o caráter {car[0]} (alelo A) domina sobre {car[1]} (alelo a). No cruzamento {cruz}, "
                  f"a probabilidade de um descendente apresentar {fen} é",
                  br(p), [br(x) for x in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1), Fraction(0), Fraction(1, 8), Fraction(2, 3)) if x != p],
                  numerica=lambda s: float(Fraction(s)), rnd=r)


@modelo("biologia", "ecologia", "cadeias_e_teias", "medio")
def b_energia(r):
    e, niv = r.choice([10000, 20000, 50000, 100000, 500000, 1000000]), r.choice([2, 3, 4])
    nomes = {2: "consumidores primários", 3: "consumidores secundários", 4: "consumidores terciários"}
    res = e / 10 ** (niv - 1)
    return montar(f"Em uma cadeia alimentar, os produtores fixam {br(e)} kcal. Considerando que cerca de 10% da energia "
                  f"passa de um nível trófico ao seguinte, a energia disponível para os {nomes[niv]} é de aproximadamente",
                  f"{br(res)} kcal", [f"{br(x)} kcal" for x in (e / 10 ** niv, e / 10 ** (niv - 2) if niv > 2 else e, e * 0.9, res * 2, e / niv)],
                  numerica=lambda s: float(s.split(" kcal")[0].replace(" ", "").replace(",", ".")), rnd=r)


ORGANELAS = [("mitocôndria", "respiração celular e produção de ATP"), ("cloroplasto", "fotossíntese"),
             ("ribossomo", "síntese de proteínas"), ("complexo golgiense", "modificação, armazenamento e secreção de substâncias"),
             ("lisossomo", "digestão intracelular"), ("retículo endoplasmático liso", "síntese de lipídios"),
             ("núcleo", "armazenamento do material genético"), ("vacúolo de plantas", "armazenamento de água e regulação osmótica"),
             ("membrana plasmática", "controle da entrada e saída de substâncias"), ("centríolo", "organização dos microtúbulos na divisão celular")]
DOENCAS = [("dengue", "vírus", "mosquito Aedes aegypti"), ("malária", "protozoário", "mosquito Anopheles"),
           ("doença de Chagas", "protozoário", "barbeiro (triatomíneo)"), ("tuberculose", "bactéria", "gotículas respiratórias"),
           ("cólera", "bactéria", "água e alimentos contaminados"), ("leptospirose", "bactéria", "água com urina de roedores"),
           ("febre amarela", "vírus", "mosquitos Aedes e Haemagogus"), ("esquistossomose", "verme (platelminto)", "contato com água com larvas"),
           ("gripe (influenza)", "vírus", "gotículas respiratórias"), ("leishmaniose", "protozoário", "mosquito-palha"),
           ("tétano", "bactéria", "ferimentos contaminados com esporos"), ("sarampo", "vírus", "gotículas respiratórias"),
           ("ascaridíase", "verme (nematódeo)", "ingestão de ovos em alimentos e água"), ("toxoplasmose", "protozoário", "ingestão de cistos em carne malcozida ou fezes de gato")]
BIOMAS = [("Amazônia", "floresta densa, alta pluviosidade e maior biodiversidade do país"),
          ("Cerrado", "vegetação de savana, árvores de troncos tortuosos e estação seca definida"),
          ("Caatinga", "vegetação xerófila, clima semiárido e plantas que perdem folhas na seca"),
          ("Mata Atlântica", "floresta úmida costeira, hoje reduzida a pequena parte da área original"),
          ("Pampa", "campos com predomínio de gramíneas, no extremo sul do país"),
          ("Pantanal", "planície alagável com cheias periódicas")]


def tabela_pareada(r, itens, campo_pergunta, campo_resposta, rotulo):
    """'Assinale a associação correta': escolhe 1 item e 4 respostas de outros itens."""
    alvo = r.choice(itens)
    outros = [x for x in itens if x[campo_resposta] != alvo[campo_resposta]]
    if len(outros) < 4:
        return None
    return montar(rotulo.format(x=alvo[campo_pergunta]), alvo[campo_resposta],
                  [o[campo_resposta] for o in r.sample(outros, len(outros))], rnd=r)


def associacao_multipla(r, itens, rotulo, n=3):
    """Alternativas com 3 pares 'X – Y'; só uma tem todos os pares corretos (gera muitas combinações distintas)."""
    escolha = r.sample(itens, n)
    validos = {(a, b) for a, b in itens}
    correta = "; ".join(f"{a} – {b}" for a, b in escolha)
    erradas = []
    for _ in range(12):
        bs = [b for _, b in escolha]
        r.shuffle(bs)
        if bs != [b for _, b in escolha]:
            erradas.append("; ".join(f"{a} – {b}" for (a, _), b in zip(escolha, bs)))
        troca = r.choice([x for x in itens if x not in escolha])
        k = r.randrange(n)
        bs2 = [b for _, b in escolha]
        bs2[k] = troca[1]
        erradas.append("; ".join(f"{a} – {b}" for (a, _), b in zip(escolha, bs2)))
    # só vale como errada se tiver ao menos um par factualmente incorreto (evita duas respostas certas)
    erradas = [e for e in erradas if any(tuple(par.split(" – ", 1)) not in validos for par in e.split("; "))]
    return montar(rotulo, correta, erradas, rnd=r)


@modelo("biologia", "citologia", "organelas", "facil")
def b_organela(r):
    if r.random() < 0.5:
        return tabela_pareada(r, ORGANELAS, 0, 1, "Na célula, a estrutura chamada {x} tem como principal função a")
    return associacao_multipla(r, ORGANELAS, "Assinale a alternativa que associa corretamente cada estrutura celular à sua função.")


@modelo("biologia", "saude", "doencas_infecciosas", "medio")
def b_doenca(r):
    x = r.choice(DOENCAS)
    if r.random() < 0.5:
        outros = list({d[1] for d in DOENCAS} - {x[1]}) + ["fungo", "príon"]
        return montar(f"A doença conhecida como {x[0]} é causada por", x[1], r.sample(outros, len(outros)), rnd=r)
    return associacao_multipla(r, [(d[0], d[2]) for d in DOENCAS],
                               "Assinale a alternativa que relaciona corretamente cada doença à sua principal forma de transmissão.")


@modelo("biologia", "ecologia", "biomas", "facil")
def b_bioma(r):
    return tabela_pareada(r, BIOMAS, 1, 0, "O bioma brasileiro caracterizado por {x} é o(a)")


# ======================================================================= HISTÓRIA
EVENTOS = [("Chegada da esquadra de Cabral", 1500, "Colônia"), ("Criação das capitanias hereditárias", 1534, "Colônia"),
           ("Instalação do Governo-Geral", 1549, "Colônia"), ("Inconfidência Mineira", 1789, "Colônia"),
           ("Chegada da Corte portuguesa ao Brasil", 1808, "Colônia"), ("Independência do Brasil", 1822, "Império"),
           ("Abdicação de D. Pedro I", 1831, "Império"), ("Lei Eusébio de Queirós", 1850, "Império"),
           ("Lei de Terras", 1850, "Império"), ("Guerra do Paraguai (início)", 1864, "Império"),
           ("Lei do Ventre Livre", 1871, "Império"), ("Lei Áurea", 1888, "Império"),
           ("Proclamação da República", 1889, "Primeira República"), ("Guerra de Canudos (fim)", 1897, "Primeira República"),
           ("Revolta da Vacina", 1904, "Primeira República"), ("Revolta da Chibata", 1910, "Primeira República"),
           ("Semana de Arte Moderna", 1922, "Primeira República"), ("Revolução de 1930", 1930, "Era Vargas"),
           ("Instauração do Estado Novo", 1937, "Era Vargas"), ("Criação da CLT", 1943, "Era Vargas"),
           ("Inauguração de Brasília", 1960, "República Democrática (1946–1964)"),
           ("Golpe civil-militar", 1964, "Ditadura Militar"), ("Decretação do AI-5", 1968, "Ditadura Militar"),
           ("Lei da Anistia", 1979, "Ditadura Militar"), ("Campanha Diretas Já", 1984, "Ditadura Militar"),
           ("Promulgação da Constituição Cidadã", 1988, "Nova República"), ("Lançamento do Plano Real", 1994, "Nova República")]
EVENTOS_GERAIS = [("Queda de Constantinopla", 1453), ("Reforma Protestante (95 teses)", 1517), ("Revolução Gloriosa", 1688),
                  ("Independência dos Estados Unidos", 1776), ("Revolução Francesa", 1789), ("Independência do Haiti", 1804),
                  ("Unificação da Alemanha", 1871), ("Início da Primeira Guerra Mundial", 1914), ("Revolução Russa", 1917),
                  ("Quebra da Bolsa de Nova York", 1929), ("Início da Segunda Guerra Mundial", 1939),
                  ("Fundação da ONU", 1945), ("Revolução Cubana", 1959), ("Queda do Muro de Berlim", 1989), ("Fim da União Soviética", 1991)]


def seculo(ano):
    s = (ano - 1) // 100 + 1
    rom = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII",
           "XVIII", "XIX", "XX", "XXI"]
    return f"século {rom[s]}"


@modelo("historia", "historia_do_brasil", "republica_velha", "facil")
def h_periodo(r):
    ev = r.choice(EVENTOS); per = sorted({e[2] for e in EVENTOS})
    return montar(f"O acontecimento “{ev[0]}” ({ev[1]}) ocorreu no período da história do Brasil conhecido como",
                  ev[2], [p for p in r.sample(per, len(per)) if p != ev[2]], rnd=r)


@modelo("historia", "historia_do_brasil", "imperio", "medio")
def h_ordem(r):
    evs = r.sample(EVENTOS + [(a, b, None) for a, b in EVENTOS_GERAIS], 3)
    if len({e[1] for e in evs}) < 3:
        return None
    ordem = sorted(evs, key=lambda e: e[1])
    correta = " → ".join(e[0] for e in ordem)
    erradas = []
    import itertools
    for p in itertools.permutations(evs):
        s = " → ".join(e[0] for e in p)
        if s != correta:
            erradas.append(s)
    return montar("Assinale a alternativa que apresenta os acontecimentos em ordem cronológica, do mais antigo para o mais recente.",
                  correta, r.sample(erradas, len(erradas)), rnd=r)


@modelo("historia", "historia_geral", "revolucoes", "facil")
def h_seculo(r):
    ev = r.choice(EVENTOS_GERAIS + [(a, b) for a, b, _ in EVENTOS]); s = seculo(ev[1])
    rom = ["XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI"]
    return montar(f"O evento “{ev[0]}” ocorreu no", s, [f"século {x}" for x in r.sample(rom, len(rom))], rnd=r)


# ======================================================================= GEOGRAFIA
ESTADOS = [("Acre", "Rio Branco", "Norte"), ("Amapá", "Macapá", "Norte"), ("Amazonas", "Manaus", "Norte"), ("Pará", "Belém", "Norte"),
           ("Rondônia", "Porto Velho", "Norte"), ("Roraima", "Boa Vista", "Norte"), ("Tocantins", "Palmas", "Norte"),
           ("Alagoas", "Maceió", "Nordeste"), ("Bahia", "Salvador", "Nordeste"), ("Ceará", "Fortaleza", "Nordeste"),
           ("Maranhão", "São Luís", "Nordeste"), ("Paraíba", "João Pessoa", "Nordeste"), ("Pernambuco", "Recife", "Nordeste"),
           ("Piauí", "Teresina", "Nordeste"), ("Rio Grande do Norte", "Natal", "Nordeste"), ("Sergipe", "Aracaju", "Nordeste"),
           ("Goiás", "Goiânia", "Centro-Oeste"), ("Mato Grosso", "Cuiabá", "Centro-Oeste"), ("Mato Grosso do Sul", "Campo Grande", "Centro-Oeste"),
           ("Espírito Santo", "Vitória", "Sudeste"), ("Minas Gerais", "Belo Horizonte", "Sudeste"), ("Rio de Janeiro", "Rio de Janeiro", "Sudeste"),
           ("São Paulo", "São Paulo", "Sudeste"), ("Paraná", "Curitiba", "Sul"), ("Rio Grande do Sul", "Porto Alegre", "Sul"),
           ("Santa Catarina", "Florianópolis", "Sul")]


@modelo("geografia", "geografia_humana", "populacao", "facil")
def g_capital(r):
    e = r.choice(ESTADOS); outros = [x for x in ESTADOS if x != e]
    if r.random() < 0.5:
        return montar(f"A capital do estado de(o) {e[0]} é", e[1], [x[1] for x in r.sample(outros, 8)], rnd=r)
    return associacao_multipla(r, [(x[0], x[1]) for x in ESTADOS], "Assinale a alternativa que associa corretamente estados e suas capitais.")


@modelo("geografia", "geografia_humana", "urbanizacao", "facil")
def g_regiao(r):
    e = r.choice(ESTADOS)
    return montar(f"O estado de(o) {e[0]} pertence à região", e[2],
                  r.sample(["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"], 5), rnd=r)


CIDADES_FUSO = [("Lisboa (inverno)", 0), ("Londres (inverno)", 0), ("Paris (inverno)", 1), ("Berlim (inverno)", 1),
                ("Moscou", 3), ("Dubai", 4), ("Nova Délhi", 5.5), ("Pequim", 8), ("Tóquio", 9), ("Sydney (verão)", 11),
                ("Nova York (inverno)", -5), ("Cidade do México", -6), ("Los Angeles (inverno)", -8), ("Buenos Aires", -3),
                ("Lima", -5), ("Santiago (verão)", -3), ("Joanesburgo", 2), ("Cairo", 2), ("Manaus", -4), ("Rio Branco", -5)]


@modelo("geografia", "geografia_fisica", "cartografia", "medio")
def g_fuso(r):
    c, off = r.choice(CIDADES_FUSO); h = r.choice(range(0, 24))
    alvo = (h + (off - (-3))) % 24
    fmt = lambda x: f"{int(x)} h" + (f" {int(round((x % 1) * 60))} min" if x % 1 else "")
    errs = [(h - (off + 3)) % 24, (h + off) % 24, (alvo + 1) % 24, (alvo - 1) % 24, (h + 3) % 24]
    return montar(f"Quando são {h} h em Brasília (UTC−3), que horas são em {c} (UTC{'+' if off >= 0 else '−'}{br(abs(off), 1)})? "
                  f"Desconsidere a eventual mudança de data.",
                  fmt(alvo), [fmt(x) for x in errs], numerica=lambda s: sum(int(p) * (60 if u == 'h' else 1) for p, u in re.findall(r"(\d+) (h|min)", s)), rnd=r)


@modelo("geografia", "geografia_humana", "populacao", "medio")
def g_densidade(r):
    pop, area = r.choice(range(50, 5001, 50)) * 1000, r.choice(range(100, 50001, 100))
    d = pop / area
    return montar(f"Um município tem {br(pop)} habitantes e área de {br(area)} km². Sua densidade demográfica é de, "
                  f"aproximadamente,", f"{br(d, 1)} hab./km²",
                  [f"{br(x, 1)} hab./km²" for x in (area / pop * 1000, d * 10, d / 10, pop / area / 1000, d * 2)],
                  numerica=num, rnd=r)


CLIMAS = [("equatorial", "quente e úmido o ano todo, com chuvas abundantes"), ("tropical", "quente, com verão chuvoso e inverno seco"),
          ("semiárido", "quente, com chuvas escassas e irregulares"), ("subtropical", "estações bem definidas e chuvas distribuídas ao longo do ano"),
          ("tropical de altitude", "temperaturas mais amenas devido à altitude, com verão chuvoso"),
          ("tropical úmido (litorâneo)", "quente e úmido, influenciado pela massa Tropical Atlântica")]


@modelo("geografia", "geografia_fisica", "clima", "facil")
def g_clima(r):
    return tabela_pareada(r, CLIMAS, 0, 1, "O clima {x}, presente no Brasil, é caracterizado por ser")


# ======================================================================= FILOSOFIA / SOCIOLOGIA
FILOSOFOS = [("Sócrates", "método da maiêutica e o “conhece-te a ti mesmo”"), ("Platão", "teoria das ideias e alegoria da caverna"),
             ("Aristóteles", "ética das virtudes e o meio-termo"), ("Santo Agostinho", "conciliação entre fé cristã e filosofia platônica"),
             ("Tomás de Aquino", "cinco vias para a demonstração da existência de Deus"), ("Maquiavel", "separação entre ética e política em O Príncipe"),
             ("Descartes", "dúvida metódica e o “penso, logo existo”"), ("Hobbes", "estado de natureza como guerra de todos contra todos"),
             ("Locke", "direitos naturais à vida, à liberdade e à propriedade"), ("Rousseau", "vontade geral e contrato social"),
             ("Kant", "imperativo categórico"), ("Hegel", "dialética e filosofia da história"), ("Nietzsche", "crítica à moral e conceito de super-homem"),
             ("Sartre", "a existência precede a essência"), ("Simone de Beauvoir", "“não se nasce mulher, torna-se mulher”"),
             ("Hannah Arendt", "banalidade do mal"), ("Montesquieu", "separação dos três poderes"), ("Bacon", "método indutivo e experimental"),
             ("Hume", "empirismo cético e crítica à causalidade"), ("Epicuro", "busca do prazer como ausência de dor e perturbação")]
SOCIOLOGOS = [("Émile Durkheim", "fato social"), ("Max Weber", "ação social e tipos de dominação"), ("Karl Marx", "luta de classes e mais-valia"),
              ("Pierre Bourdieu", "capital cultural e habitus"), ("Zygmunt Bauman", "modernidade líquida"), ("Michel Foucault", "relações de poder e sociedade disciplinar"),
              ("Gilberto Freyre", "Casa-Grande & Senzala"), ("Sérgio Buarque de Holanda", "o “homem cordial”"),
              ("Florestan Fernandes", "integração do negro na sociedade de classes"), ("Auguste Comte", "positivismo"),
              ("Theodor Adorno", "indústria cultural"), ("Darcy Ribeiro", "formação do povo brasileiro"), ("Erving Goffman", "representação do eu na vida cotidiana")]


@modelo("filosofia", "filosofia", "etica", "medio")
def fi_conceito(r):
    if r.random() < 0.5:
        return tabela_pareada(r, FILOSOFOS, 0, 1, "Um conceito ou ideia central associado ao pensamento de {x} é")
    return associacao_multipla(r, FILOSOFOS, "Assinale a alternativa que associa corretamente cada pensador a uma ideia de sua filosofia.")


@modelo("sociologia", "sociologia", "classicos", "medio")
def so_conceito(r):
    if r.random() < 0.5:
        return tabela_pareada(r, SOCIOLOGOS, 1, 0, "O conceito ou obra “{x}” está associado ao pensamento de")
    return associacao_multipla(r, SOCIOLOGOS, "Assinale a alternativa que associa corretamente cada autor a um conceito ou obra.")


# ======================================================================= LÍNGUA PORTUGUESA
CONECTIVOS = [("embora", "concessão"), ("porque", "causa"), ("portanto", "conclusão"), ("mas", "oposição"), ("se", "condição"),
              ("quando", "tempo"), ("assim como", "comparação"), ("para que", "finalidade"), ("de modo que", "consequência"),
              ("conforme", "conformidade"), ("à medida que", "proporção"), ("além disso", "adição"), ("contudo", "oposição"),
              ("logo", "conclusão"), ("caso", "condição"), ("visto que", "causa"), ("ainda que", "concessão"), ("a fim de que", "finalidade")]
FIGURAS = [("“Seus olhos são duas estrelas.”", "metáfora"), ("“Ele é forte como um touro.”", "comparação"),
           ("“Li Machado de Assis nas férias.”", "metonímia"), ("“Morri de rir com a piada.”", "hipérbole"),
           ("“O vento sussurrava segredos à janela.”", "personificação (prosopopeia)"), ("“Ele partiu desta para melhor.”", "eufemismo"),
           ("“Que belo trabalho! Errou todas as questões.”", "ironia"), ("“O tique-taque do relógio me acordou.”", "onomatopeia"),
           ("“Subir para cima.”", "pleonasmo"), ("“Um silêncio ensurdecedor tomou a sala.”", "paradoxo (oxímoro)"),
           ("“O rato roeu a roupa do rei de Roma.”", "aliteração"), ("“Nem tudo que reluz é ouro.”", "provérbio com sentido conotativo")]
FUNCOES = [("referencial", "transmitir informações de forma objetiva, como em notícias"),
           ("emotiva", "expressar sentimentos e opiniões do emissor"), ("conativa", "convencer ou influenciar o receptor, como em anúncios"),
           ("fática", "testar ou manter o canal de comunicação, como em “Alô? Está me ouvindo?”"),
           ("metalinguística", "usar a linguagem para falar da própria linguagem, como em dicionários"),
           ("poética", "valorizar a forma e a sonoridade da mensagem")]


@modelo("lingua_portuguesa", "gramatica", "coesao_e_coerencia", "medio")
def p_conectivo(r):
    c, rel = r.choice(CONECTIVOS); rels = sorted({x[1] for x in CONECTIVOS} - {rel})
    return montar(f"Em textos argumentativos, o conectivo “{c}” costuma estabelecer relação de", rel, r.sample(rels, len(rels)), rnd=r)


@modelo("lingua_portuguesa", "gramatica", "semantica", "facil")
def p_figura(r):
    f, nome = r.choice(FIGURAS); outros = sorted({x[1] for x in FIGURAS} - {nome})
    return montar(f"No enunciado {f}, predomina a figura de linguagem denominada", nome, r.sample(outros, len(outros)), rnd=r)


@modelo("lingua_portuguesa", "interpretacao", "generos_textuais", "facil")
def p_funcao(r):
    if r.random() < 0.5:
        return tabela_pareada(r, FUNCOES, 1, 0, "Quando o objetivo principal de um texto é {x}, predomina a função da linguagem")
    return associacao_multipla(r, FUNCOES, "Assinale a alternativa que associa corretamente as funções da linguagem a seus objetivos.")


# ======================================================================= LITERATURA
OBRAS = [("Os Lusíadas", "Luís de Camões", "Classicismo"), ("Marília de Dirceu", "Tomás Antônio Gonzaga", "Arcadismo"),
         ("Iracema", "José de Alencar", "Romantismo"), ("O Guarani", "José de Alencar", "Romantismo"),
         ("Navio Negreiro", "Castro Alves", "Romantismo"), ("Lira dos Vinte Anos", "Álvares de Azevedo", "Romantismo"),
         ("Memórias de um Sargento de Milícias", "Manuel Antônio de Almeida", "Romantismo"),
         ("Memórias Póstumas de Brás Cubas", "Machado de Assis", "Realismo"), ("Dom Casmurro", "Machado de Assis", "Realismo"),
         ("Quincas Borba", "Machado de Assis", "Realismo"), ("O Cortiço", "Aluísio Azevedo", "Naturalismo"),
         ("O Ateneu", "Raul Pompeia", "Realismo"), ("Broquéis", "Cruz e Sousa", "Simbolismo"),
         ("Os Sertões", "Euclides da Cunha", "Pré-Modernismo"), ("Triste Fim de Policarpo Quaresma", "Lima Barreto", "Pré-Modernismo"),
         ("Eu", "Augusto dos Anjos", "Pré-Modernismo"), ("Macunaíma", "Mário de Andrade", "Modernismo (1ª fase)"),
         ("Pauliceia Desvairada", "Mário de Andrade", "Modernismo (1ª fase)"), ("Vidas Secas", "Graciliano Ramos", "Modernismo (2ª fase)"),
         ("O Quinze", "Rachel de Queiroz", "Modernismo (2ª fase)"), ("Capitães da Areia", "Jorge Amado", "Modernismo (2ª fase)"),
         ("Sentimento do Mundo", "Carlos Drummond de Andrade", "Modernismo (2ª fase)"),
         ("Grande Sertão: Veredas", "Guimarães Rosa", "Modernismo (3ª fase)"), ("A Hora da Estrela", "Clarice Lispector", "Modernismo (3ª fase)"),
         ("Morte e Vida Severina", "João Cabral de Melo Neto", "Modernismo (3ª fase)"), ("Quarto de Despejo", "Carolina Maria de Jesus", "Literatura contemporânea")]


@modelo("literatura", "literatura", "analise_de_obras", "facil")
def l_autor(r):
    o = r.choice(OBRAS); autores = sorted({x[1] for x in OBRAS} - {o[1]})
    return montar(f"A obra “{o[0]}” foi escrita por", o[1], r.sample(autores, len(autores)), rnd=r)


@modelo("literatura", "literatura", "escolas_literarias", "medio")
def l_escola(r):
    o = r.choice(OBRAS); esc = sorted({x[2] for x in OBRAS} - {o[2]})
    if r.random() < 0.6:
        return montar(f"“{o[0]}”, de {o[1]}, é uma obra associada ao", o[2], r.sample(esc, len(esc)), rnd=r)
    return associacao_multipla(r, [(x[0], x[1]) for x in OBRAS], "Assinale a alternativa que associa corretamente obras e autores.")


# ======================================================================= LÍNGUAS ESTRANGEIRAS
FALSOS_EN = [("actually", "na verdade"), ("pretend", "fingir"), ("push", "empurrar"), ("library", "biblioteca"),
             ("college", "faculdade"), ("parents", "pais"), ("eventually", "finalmente, por fim"), ("lunch", "almoço"),
             ("exquisite", "refinado, requintado"), ("fabric", "tecido"), ("injury", "ferimento, lesão"),
             ("realize", "perceber"), ("costume", "fantasia (roupa)"), ("novel", "romance (livro)"), ("sensible", "sensato"),
             ("tax", "imposto"), ("data", "dados"), ("prejudice", "preconceito"), ("lecture", "palestra"), ("support", "apoiar")]
FALSOS_ES = [("exquisito", "delicioso, refinado"), ("embarazada", "grávida"), ("polvo", "pó"), ("borrar", "apagar"),
             ("cena", "jantar"), ("oficina", "escritório"), ("rato", "momento, instante"), ("ralo", "raro, estranho"),
             ("salsa", "molho"), ("taza", "xícara"), ("zurdo", "canhoto"), ("vaso", "copo"), ("pelado", "careca"),
             ("cadera", "quadril"), ("apellido", "sobrenome"), ("brincar", "pular, saltar"), ("aceite", "azeite"),
             ("largo", "comprido"), ("tirar", "jogar fora, atirar"), ("sitio", "lugar")]


@modelo("lingua_estrangeira", "ingles", "compreensao_textual", "facil")
def e_ingles(r):
    w, t = r.choice(FALSOS_EN); outros = [x[1] for x in FALSOS_EN if x[0] != w]
    return montar(f"Em textos em língua inglesa, a palavra “{w}” deve ser entendida, em português, como", t, r.sample(outros, len(outros)), rnd=r)


@modelo("lingua_estrangeira", "espanhol", "compreensao_textual", "facil")
def e_espanhol(r):
    w, t = r.choice(FALSOS_ES); outros = [x[1] for x in FALSOS_ES if x[0] != w]
    return montar(f"Em espanhol, a palavra “{w}” — que pode confundir falantes de português — significa", t, r.sample(outros, len(outros)), rnd=r)


# ======================================================================= ARTES / EDUCAÇÃO FÍSICA / TECNOLOGIAS
MOVIMENTOS = [("Renascimento", "perspectiva, proporção e valorização do ser humano", "Leonardo da Vinci"),
              ("Barroco", "contraste entre luz e sombra, dramaticidade e religiosidade", "Aleijadinho"),
              ("Impressionismo", "pinceladas soltas e registro dos efeitos da luz ao ar livre", "Claude Monet"),
              ("Cubismo", "decomposição das formas em planos geométricos", "Pablo Picasso"),
              ("Surrealismo", "imagens oníricas e exploração do inconsciente", "Salvador Dalí"),
              ("Expressionismo", "distorção das formas para expressar emoções intensas", "Edvard Munch"),
              ("Pop Art", "uso de imagens da cultura de massa e da publicidade", "Andy Warhol"),
              ("Modernismo brasileiro", "busca de uma arte nacional e ruptura com o academicismo", "Tarsila do Amaral"),
              ("Neoconcretismo", "participação do espectador e obras interativas", "Lygia Clark")]
ESPORTES = [("futebol", 11), ("vôlei", 6), ("basquete", 5), ("handebol", 7), ("futsal", 5), ("polo aquático", 7), ("rúgbi union", 15),
            ("vôlei de praia", 2), ("hóquei na grama", 11), ("beisebol", 9)]
TERMOS_TI = [("phishing", "golpe que imita mensagens legítimas para roubar dados pessoais"),
             ("fake news", "notícia falsa produzida para parecer verdadeira e circular amplamente"),
             ("algoritmo", "sequência finita de instruções para resolver um problema"),
             ("cookie", "pequeno arquivo que um site salva no navegador para lembrar informações do usuário"),
             ("backup", "cópia de segurança de dados"), ("firewall", "sistema que controla o tráfego de rede para bloquear acessos indevidos"),
             ("deepfake", "vídeo ou áudio manipulado por inteligência artificial para imitar uma pessoa real"),
             ("bolha de filtro", "isolamento em conteúdos que confirmam as próprias opiniões, causado por algoritmos de recomendação"),
             ("autenticação em dois fatores", "verificação de identidade que exige duas formas diferentes de comprovação"),
             ("spam", "mensagem não solicitada enviada em massa"),
             ("malware", "programa criado para danificar sistemas ou roubar informações"),
             ("ransomware", "programa malicioso que sequestra dados e exige pagamento para liberá-los"),
             ("nuvem (cloud)", "armazenamento e processamento de dados em servidores acessados pela internet"),
             ("engenharia social", "manipulação psicológica de pessoas para obter informações confidenciais"),
             ("LGPD", "lei brasileira que regula o tratamento de dados pessoais"),
             ("criptografia", "codificação de dados para que só pessoas autorizadas consigam lê-los")]


@modelo("artes", "artes", "artes_visuais", "medio")
def a_mov(r):
    m = r.choice(MOVIMENTOS)
    if r.random() < 0.5:
        return montar(f"A obra que apresenta {m[1]} está ligada ao", m[0], [x[0] for x in r.sample(MOVIMENTOS, len(MOVIMENTOS)) if x != m], rnd=r)
    return associacao_multipla(r, [(x[0], x[2]) for x in MOVIMENTOS], "Assinale a alternativa que associa corretamente movimentos artísticos a artistas representativos.")


@modelo("educacao_fisica", "educacao_fisica", "praticas_corporais", "facil")
def ef_esporte(r):
    e, n = r.choice(ESPORTES)
    return montar(f"Em uma partida oficial de {e}, cada equipe inicia o jogo com quantos atletas em quadra/campo?", str(n),
                  [str(x) for x in r.sample([2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15], 11)], numerica=int, rnd=r)


@modelo("educacao_fisica", "educacao_fisica", "saude_e_qualidade_de_vida", "medio")
def ef_imc(r):
    h = r.choice([1.50, 1.55, 1.60, 1.65, 1.70, 1.75, 1.80, 1.85, 1.90]); imc = r.choice(range(17, 36))
    m = round(imc * h * h, 1); calc = m / (h * h)
    return montar(f"O índice de massa corporal (IMC) é a massa (kg) dividida pelo quadrado da altura (m). Uma pessoa com "
                  f"{br(m, 1)} kg e {br(h, 2)} m tem IMC de aproximadamente", br(round(calc, 1), 1),
                  [br(round(x, 1), 1) for x in (m / h, m * h * h / 100, calc + 3, calc - 3, m / (2 * h))],
                  numerica=lambda s: float(s.replace(",", ".")), rnd=r)


@modelo("tecnologias_da_comunicacao", "tecnologias_da_comunicacao", "midias_digitais", "facil")
def t_termo(r):
    if r.random() < 0.6:
        return tabela_pareada(r, TERMOS_TI, 0, 1, "No ambiente digital, o termo “{x}” refere-se a")
    return associacao_multipla(r, TERMOS_TI, "Assinale a alternativa que associa corretamente termos do mundo digital a seus significados.")


# ======================================================================= modelos extras (linguagens, artes, ed. física)
@modelo("lingua_portuguesa", "gramatica", "coesao_e_coerencia", "medio")
def p_conectivos_assoc(r):
    return associacao_multipla(r, CONECTIVOS, "Assinale a alternativa que associa corretamente cada conectivo à relação de sentido que ele costuma estabelecer.")


@modelo("lingua_portuguesa", "gramatica", "semantica", "medio")
def p_figuras_assoc(r):
    return associacao_multipla(r, FIGURAS, "Assinale a alternativa que associa corretamente cada enunciado à figura de linguagem predominante.")


FRASES_REL = {
    "concessão": ["___ estivesse cansada, ela terminou o trabalho.", "O time perdeu, ___ tenha jogado melhor."],
    "causa": ["Ficamos em casa ___ chovia muito.", "O evento foi adiado ___ faltou energia."],
    "condição": ["___ você estudar, terá melhores resultados.", "Iremos à praia ___ o tempo melhore."],
    "finalidade": ["Estudou bastante ___ fosse aprovado.", "Fechou a janela ___ o barulho não entrasse."],
    "tempo": ["___ o sinal tocou, todos saíram.", "Ligue para mim ___ chegar em casa."],
    "conclusão": ["Ele treinou muito; ___, está preparado.", "Choveu a noite toda; ___, as ruas estão molhadas."],
}
CONECT_REL = {"concessão": ["embora", "ainda que"], "causa": ["porque", "visto que"], "condição": ["se", "caso"],
              "finalidade": ["para que", "a fim de que"], "tempo": ["quando", "assim que"], "conclusão": ["portanto", "logo"]}


@modelo("lingua_portuguesa", "gramatica", "coesao_e_coerencia", "medio")
def p_lacuna(r):
    rel = r.choice(list(FRASES_REL)); frase = r.choice(FRASES_REL[rel])
    corr = r.choice(CONECT_REL[rel]) if rel != "condição" or frase.startswith("Iremos") is False else "caso"
    if rel == "condição" and frase.startswith("Iremos"):
        corr = "caso"
    if rel == "condição" and frase.startswith("___ você"):
        corr = "se"
    if rel == "tempo" and "chegar" in frase:
        corr = "assim que"
    if rel == "tempo" and "sinal" in frase:
        corr = "quando"
    outros = [c for k, v in CONECT_REL.items() if k != rel for c in v]
    return montar(f"Assinale o conectivo que completa adequadamente a frase, estabelecendo relação de {rel}: “{frase}”",
                  corr, r.sample(outros, len(outros)), rnd=r)


@modelo("lingua_estrangeira", "ingles", "compreensao_textual", "medio")
def e_ingles_assoc(r):
    if r.random() < 0.3:
        w, t = r.choice(FALSOS_EN)
        return montar(f"Qual palavra inglesa corresponde, em português, a “{t}”?", w, [x[0] for x in r.sample(FALSOS_EN, len(FALSOS_EN)) if x[0] != w], rnd=r)
    return associacao_multipla(r, FALSOS_EN, "Assinale a alternativa que traduz corretamente as palavras inglesas (muitas são falsos cognatos).")


@modelo("lingua_estrangeira", "espanhol", "compreensao_textual", "medio")
def e_espanhol_assoc(r):
    if r.random() < 0.3:
        w, t = r.choice(FALSOS_ES)
        return montar(f"Qual palavra espanhola corresponde, em português, a “{t}”?", w, [x[0] for x in r.sample(FALSOS_ES, len(FALSOS_ES)) if x[0] != w], rnd=r)
    return associacao_multipla(r, FALSOS_ES, "Assinale a alternativa que traduz corretamente as palavras espanholas (heterossemânticos).")


@modelo("artes", "artes", "artes_visuais", "facil")
def a_artista(r):
    m = r.choice(MOVIMENTOS)
    return montar(f"O(a) artista {m[2]} é um nome representativo do(a)", m[0], [x[0] for x in r.sample(MOVIMENTOS, len(MOVIMENTOS)) if x != m], rnd=r)


@modelo("artes", "artes", "artes_visuais", "medio")
def a_caract_assoc(r):
    return associacao_multipla(r, [(x[0], x[1]) for x in MOVIMENTOS], "Assinale a alternativa que associa corretamente movimentos artísticos e suas características.")


@modelo("educacao_fisica", "educacao_fisica", "saude_e_qualidade_de_vida", "medio")
def ef_fcmax(r):
    idade, pct = r.choice(range(14, 71)), r.choice([50, 60, 65, 70, 75, 80, 85, 90])
    fc = 220 - idade; alvo = round(fc * pct / 100)
    return montar(f"Uma estimativa comum da frequência cardíaca máxima é 220 menos a idade. Para uma pessoa de {idade} anos "
                  f"que deseja treinar a {pct}% dessa frequência máxima, a frequência-alvo é de aproximadamente",
                  f"{alvo} bpm", [f"{x} bpm" for x in (fc, round(220 * pct / 100), alvo + 15, alvo - 15, round((220 + idade) * pct / 100))],
                  numerica=num, rnd=r)


@modelo("educacao_fisica", "educacao_fisica", "praticas_corporais", "facil")
def ef_esporte_assoc(r):
    return associacao_multipla(r, [(e, f"{n} atletas") for e, n in ESPORTES], "Assinale a alternativa que associa corretamente cada esporte ao número de atletas por equipe em jogo.")


@modelo("educacao_fisica", "educacao_fisica", "saude_e_qualidade_de_vida", "facil")
def ef_imc2(r):
    h = r.choice([x / 100 for x in range(148, 201)]); m = r.choice(range(40, 131))
    imc = m / (h * h)
    return montar(f"O índice de massa corporal (IMC) é calculado dividindo-se a massa (kg) pelo quadrado da altura (m). "
                  f"O IMC de uma pessoa com {m} kg e {br(h, 2)} m de altura é de aproximadamente", br(round(imc, 1), 1),
                  [br(round(x, 1), 1) for x in (m / h, imc + 4, imc - 4, m / (2 * h), imc * 1.5)],
                  numerica=lambda s: float(s.replace(",", ".")), rnd=r)


# ======================================================================= produção em massa
def produzir(alvo_por_disciplina: int, semente: int = 2026, max_tentativas: int = 400_000, max_por_modelo: int | None = None):
    from . import templates2  # noqa: F401  (registra o lote 2 de modelos)
    rnd = random.Random(semente)
    por_modelo: dict[str, int] = {}
    por_disc: dict[str, list] = {}
    for g in GERADORES:
        por_disc.setdefault(g[0], []).append(g)
    saida, vistos = [], set()
    for disc, gens in sorted(por_disc.items()):
        n = tent = 0
        while n < alvo_por_disciplina and tent < max_tentativas:
            tent += 1
            d_, ass, sub, dif, fn = gens[tent % len(gens)]
            if max_por_modelo and por_modelo.get(fn.__name__, 0) >= max_por_modelo:
                if all(por_modelo.get(g[4].__name__, 0) >= max_por_modelo for g in gens):
                    break
                continue
            try:
                res = fn(rnd)
            except (ZeroDivisionError, ValueError, IndexError, AttributeError, TypeError):
                res = None
            if not res:
                continue
            enun, alts, gab = res
            chave = hashlib.sha1((re.sub(r"\s+", " ", enun.lower()) + "|" + alts["ABCDE".index(gab)]).encode()).hexdigest()
            if chave in vistos or len(set(alts)) != 5:
                continue
            if all(re.match(r"^(R\$ )?\d", x) for x in alts) and not any("/" in x or " h" in x for x in alts):
                try:
                    if len({num(x) for x in alts}) != 5:
                        continue  # dois valores iguais com formatação diferente
                except AttributeError:
                    pass
            vistos.add(chave)
            por_modelo[fn.__name__] = por_modelo.get(fn.__name__, 0) + 1
            n += 1
            saida.append({"disciplina": disc, "assunto": ass, "subassunto": sub, "dificuldade": dif, "modelo": fn.__name__,
                          "enunciado": enun, "alternativas": alts, "gabarito": gab, "chave": chave})
    return saida
