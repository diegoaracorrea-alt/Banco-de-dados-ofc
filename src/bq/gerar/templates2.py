"""Lote 2 de modelos: novos assuntos (variedade) — mesmas garantias do lote 1."""
from __future__ import annotations

import math
import random
from fractions import Fraction

from .templates import (NOMES, associacao_multipla, br, brl, modelo, montar, num, tabela_pareada)

# ======================================================================= MATEMÁTICA
@modelo("matematica", "aritmetica", "juros", "dificil")
def m_juros_compostos(r):
    c = r.choice(range(1000, 50001, 1000)); i = r.choice([2, 5, 10, 20]); t = r.choice([2, 3])
    m = c * (1 + i / 100) ** t
    return montar(f"Um capital de {brl(c)} foi aplicado a juros compostos de {i}% ao ano. Após {t} anos, o montante será de",
                  brl(m), [brl(x) for x in (c * (1 + i * t / 100), m - c, c * i * t / 100, m * (1 + i / 100), c + c * i / 100)],
                  numerica=num, rnd=r)


@modelo("matematica", "aritmetica", "porcentagem", "medio")
def m_variacao(r):
    a = r.choice(range(20, 401, 5)); b = r.choice([x for x in range(20, 401, 5) if x != a])
    v = (b - a) / a * 100
    if abs(v * 10 - round(v * 10)) > 1e-9:
        return None
    pal = "aumento" if b > a else "redução"
    return montar(f"O número de inscritos em um curso passou de {a} para {b}. Em relação ao valor inicial, houve {pal} de",
                  f"{br(abs(v), 1)}%", [f"{br(abs(x), 1)}%" for x in ((b - a) / b * 100, abs(b - a), v / 2, v * 2, 100 - abs(v))],
                  numerica=num, rnd=r)


@modelo("matematica", "geometria_plana", "circunferencia", "medio")
def m_circulo(r):
    raio = r.choice(range(1, 31)); pi = 3
    tipo = r.choice(["área", "comprimento"])
    v = pi * raio ** 2 if tipo == "área" else 2 * pi * raio
    un = "m²" if tipo == "área" else "m"
    alvo = "a área do canteiro" if tipo == "área" else "o comprimento da cerca que contorna o canteiro"
    return montar(f"Um canteiro circular tem raio de {raio} m. Usando π = 3, {alvo} é de", f"{v} {un}",
                  [f"{x} {un}" for x in (2 * pi * raio if tipo == "área" else pi * raio ** 2, pi * raio, pi * (2 * raio) ** 2, v * 2, v + raio)],
                  numerica=num, rnd=r)


@modelo("matematica", "funcoes", "funcao_quadratica", "dificil")
def m_vertice(r):
    a = r.choice([-1, -2, -5]); xv = r.choice(range(1, 21)); b = -2 * a * xv; c = r.choice(range(0, 101, 5))
    yv = a * xv ** 2 + b * xv + c
    return montar(f"A altura h, em metros, de um projétil em função do tempo t, em segundos, é h(t) = −{-a}t² + {b}t + {c}. "
                  f"A altura máxima atingida é de", f"{yv} m",
                  [f"{x} m" for x in (xv, c, yv + c, b * xv, yv - xv, b)], numerica=num, rnd=r)


@modelo("matematica", "algebra", "sistemas_lineares", "medio")
def m_sistema(r):
    pa, pb = r.choice(range(2, 31)), r.choice(range(2, 31)); x, y = r.choice(range(1, 21)), r.choice(range(1, 21))
    if pa == pb:
        return None
    tot, val = x + y, pa * x + pb * y
    return montar(f"Em uma lanchonete, um suco custa R$ {pa},00 e um sanduíche custa R$ {pb},00. Um grupo comprou {tot} itens "
                  f"e pagou R$ {val},00. Quantos sucos foram comprados?", str(x),
                  [str(v) for v in (y, tot - 1 if tot - 1 != x else tot, x + 1, abs(x - 1) or tot, val // (pa + pb))],
                  numerica=num, rnd=r)


@modelo("matematica", "aritmetica", "multiplos_e_divisores", "medio")
def m_mmc(r):
    a, b = r.sample([2, 3, 4, 5, 6, 8, 9, 10, 12, 14, 15, 18, 20, 24, 30], 2)
    m = a * b // math.gcd(a, b); h0 = r.choice(range(6, 10))
    tot = h0 * 60 + m
    return montar(f"Dois ônibus partem juntos de um terminal às {h0} h. Um deles parte a cada {a} minutos e o outro a cada {b} minutos. "
                  f"Eles voltarão a partir juntos, pela primeira vez, às",
                  f"{tot // 60} h {tot % 60:02d} min", [f"{(h0 * 60 + x) // 60} h {(h0 * 60 + x) % 60:02d} min" for x in (a * b, a + b, math.gcd(a, b), max(a, b), m * 2)],
                  numerica=lambda s: int(s.split()[0]) * 60 + int(s.split()[2]), rnd=r)


@modelo("matematica", "aritmetica", "razao_e_proporcao", "medio")
def m_divisao_proporcional(r):
    a, b = r.choice(range(1, 10)), r.choice(range(1, 10)); k = r.choice(range(100, 5001, 100))
    tot = (a + b) * k; n1, n2 = r.sample(NOMES, 2)
    return montar(f"{n1} e {n2} abriram um negócio investindo valores na razão {a} : {b}. O lucro de {brl(tot)} será dividido "
                  f"proporcionalmente ao investimento. {n1} receberá", brl(a * k),
                  [brl(x) for x in (b * k, tot / 2, tot / a, a * k + k, tot - a * k + k)], numerica=num, rnd=r)


@modelo("matematica", "grandezas_e_medidas", "conversao_de_unidades", "facil")
def m_unidades(r):
    tipo = r.choice(["L→mL", "m³→L", "km→m", "kg→g", "h→min"])
    v = r.choice([0.25, 0.5, 1.2, 1.5, 2, 2.5, 3.6, 4, 7.5, 12])
    fat = {"L→mL": 1000, "m³→L": 1000, "km→m": 1000, "kg→g": 1000, "h→min": 60}[tipo]
    de, para = tipo.split("→")
    res = v * fat
    return montar(f"Convertendo {br(v, 2)} {de} para {para}, obtém-se", f"{br(res, 1)} {para}",
                  [f"{br(x, 1)} {para}" for x in (v * fat / 10, v * fat * 10, v * 100, v / fat * 1000 if fat != 1000 else v * 60, res + fat)],
                  numerica=num, rnd=r)


@modelo("matematica", "estatistica", "dispersao", "dificil")
def m_amplitude(r):
    xs = r.sample(range(10, 100), r.choice([5, 6, 7]))
    amp = max(xs) - min(xs)
    return montar(f"As temperaturas máximas, em °F, registradas em uma cidade ao longo de uma semana foram {', '.join(map(str, xs))}. "
                  f"A amplitude desses valores é", str(amp), [str(x) for x in (max(xs), min(xs), round(sum(xs) / len(xs)), amp + 2, max(xs) + min(xs))],
                  numerica=num, rnd=r)


@modelo("matematica", "probabilidade_e_combinatoria", "permutacoes", "medio")
def m_anagramas(r):
    w = r.choice(["AMOR", "LIVRO", "PRATO", "CAMPO", "FUTEBOL", "MUSICA", "TECLA", "SORTE", "BRASIL", "VERDE", "ESTUDO", "VIDA"])
    from collections import Counter
    cnt = Counter(w); res = math.factorial(len(w))
    for v in cnt.values():
        res //= math.factorial(v)
    return montar(f"Quantos anagramas distintos podem ser formados com as letras da palavra {w}?", br(res),
                  [br(x) for x in (math.factorial(len(w)), len(w) ** 2, math.factorial(len(w) - 1), res * 2, len(w) * (len(w) - 1))],
                  numerica=num, rnd=r)


# ======================================================================= FÍSICA
@modelo("fisica", "mecanica", "cinematica", "medio")
def f_queda(r):
    t = r.choice(range(1, 9)); h = 5 * t * t
    return montar(f"Uma pedra é abandonada do repouso e cai livremente, sem resistência do ar (g = 10 m/s²). "
                  f"Após {t} s de queda, a distância percorrida é de", f"{h} m",
                  [f"{x} m" for x in (10 * t, 10 * t * t, 5 * t, h * 2, h + 5)], numerica=num, rnd=r)


@modelo("fisica", "mecanica", "cinematica", "facil")
def f_mru_tempo(r):
    v, d = r.choice([40, 50, 60, 72, 80, 90, 100, 120]), r.choice(range(20, 601, 10))
    t = d / v * 60
    if t % 1:
        return None
    t = int(t)
    fmt = lambda m: f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"
    return montar(f"Um carro percorre {d} km a uma velocidade constante de {v} km/h. O tempo gasto nesse percurso é de",
                  fmt(t), [fmt(x) for x in (int(d * v / 60) if d * v % 60 == 0 else t + 10, t + 30, max(1, t - 15), t * 2, d)],
                  numerica=lambda s: (int(s.split()[0]) * 60 + int(s.split()[2])) if " h " in s else int(s.split()[0]), rnd=r)


@modelo("fisica", "mecanica", "trabalho_e_energia", "facil")
def f_trabalho(r):
    F, d = r.choice(range(10, 501, 10)), r.choice(range(2, 51))
    return montar(f"Uma pessoa empurra uma caixa com força horizontal constante de {F} N, deslocando-a {d} m na mesma direção e "
                  f"sentido da força. O trabalho realizado por essa força é de", f"{br(F * d)} J",
                  [f"{br(x)} J" for x in (F + d, F * d // 2, F * d * 2, F * 10, d * 10)], numerica=num, rnd=r)


@modelo("fisica", "mecanica", "trabalho_e_energia", "medio")
def f_potencia_mec(r):
    m, h, t = r.choice(range(10, 501, 10)), r.choice(range(2, 31)), r.choice([2, 4, 5, 8, 10, 20])
    P = m * 10 * h / t
    if P % 1:
        return None
    return montar(f"Um motor eleva uma carga de {m} kg a {h} m de altura em {t} s, com velocidade constante (g = 10 m/s²). "
                  f"A potência útil do motor é de", f"{br(P)} W",
                  [f"{br(x)} W" for x in (m * 10 * h, m * h / t, P * 2, P / 2, m * 10 * t)], numerica=num, rnd=r)


@modelo("fisica", "termologia", "dilatacao", "dificil")
def f_dilatacao(r):
    L0, dT = r.choice(range(1, 101)), r.choice(range(10, 201, 10))
    al, nome = r.choice([(12, "aço"), (24, "alumínio"), (17, "cobre"), (9, "vidro comum")])
    dL = L0 * al * 1e-6 * dT * 1000
    return montar(f"Uma barra de {nome} mede {L0} m a 20 °C. O coeficiente de dilatação linear do {nome} é {al} × 10^{{-6}} °C⁻¹. "
                  f"Aquecida até {20 + dT} °C, sua dilatação será de", f"{br(dL, 2)} mm",
                  [f"{br(x, 2)} mm" for x in (dL * 10, dL / 10, dL * 2, L0 * al * 1e-6 * (20 + dT) * 1000, dL + 1)], numerica=num, rnd=r)


@modelo("fisica", "ondulatoria", "acustica", "medio")
def f_eco(r):
    t = r.choice([0.2, 0.4, 0.5, 0.6, 1, 1.2, 1.5, 2, 3, 4]); v = 340
    d = v * t / 2
    return montar(f"Uma pessoa grita diante de um paredão e ouve o eco {br(t, 1)} s depois. Sendo 340 m/s a velocidade do som no ar, "
                  f"a distância entre a pessoa e o paredão é de", f"{br(d, 1)} m",
                  [f"{br(x, 1)} m" for x in (v * t, v / t, d / 2, v * t * 2, d + 17)], numerica=num, rnd=r)


@modelo("fisica", "eletricidade", "circuitos", "medio")
def f_carga(r):
    i, t = r.choice([0.5, 1, 2, 2.5, 4, 5, 10]), r.choice([10, 20, 30, 60, 120, 300, 600])
    return montar(f"Por um fio condutor passa uma corrente elétrica constante de {br(i, 1)} A durante {t} s. "
                  f"A quantidade de carga elétrica que atravessa a seção do fio é de", f"{br(i * t, 1)} C",
                  [f"{br(x, 1)} C" for x in (t / i, i / t, i * t / 60, i * t * 2, i + t)], numerica=num, rnd=r)


@modelo("fisica", "eletricidade", "potencia_e_consumo", "medio")
def f_potencia_eletrica(r):
    U, i = r.choice([110, 127, 220]), r.choice([0.5, 1, 2, 5, 10, 15, 20, 25])
    return montar(f"Um aparelho ligado a uma tensão de {U} V é percorrido por uma corrente de {br(i, 1)} A. "
                  f"A potência elétrica consumida é de", f"{br(U * i, 1)} W",
                  [f"{br(x, 1)} W" for x in (U / i, U + i, U * i * 2, U * i / 2, U * i * i)], numerica=num, rnd=r)


# ======================================================================= QUÍMICA
@modelo("quimica", "fisico_quimica", "solucoes", "medio")
def q_molaridade(r):
    from .templates import COMPOSTOS, dados_massas, massa_molar
    nome, comp, f = r.choice([c for c in COMPOSTOS if c[2] in ("NaCl", "C6H12O6", "NaOH", "KCl", "C12H22O11", "HCl")])
    M = massa_molar(comp); n = r.choice([0.1, 0.2, 0.5, 1, 2]); v = r.choice([0.1, 0.25, 0.5, 1, 2])
    m = M * n
    return montar(f"Dadas as massas atômicas (g/mol): {dados_massas(comp)} Dissolveram-se {br(m, 2)} g de {nome} ({f}) em água, "
                  f"obtendo-se {br(v, 2)} L de solução. A concentração em quantidade de matéria é de", f"{br(n / v, 2)} mol/L",
                  [f"{br(x, 2)} mol/L" for x in (n * v, m / v, n, n / v * 2, n / v / 10)], numerica=num, rnd=r)


@modelo("quimica", "fisico_quimica", "estequiometria", "medio")
def q_percentual(r):
    from .templates import COMPOSTOS, MASSAS, massa_molar
    nome, comp, f = r.choice(COMPOSTOS); el = r.choice(list(comp)); M = massa_molar(comp)
    p = MASSAS[el] * comp[el] / M * 100
    if abs(p * 10 - round(p * 10)) > 0.05:
        p = round(p, 1)
    dados = "; ".join(f"{e} = {br(MASSAS[e], 1)}" for e in comp)
    return montar(f"Dadas as massas atômicas (g/mol): {dados}. A porcentagem em massa do elemento {el} no(a) {nome} ({f}) é de, aproximadamente,",
                  f"{br(round(p, 1), 1)}%", [f"{br(round(x, 1), 1)}%" for x in (comp[el] / sum(comp.values()) * 100, 100 - p, p / 2 if p > 20 else p * 2,
                                                                                    MASSAS[el] / M * 100 if comp[el] > 1 else p + 10, p + 15 if p < 80 else p - 25)],
                  numerica=num, rnd=r)


@modelo("quimica", "fisico_quimica", "estequiometria", "dificil")
def q_gas_ideal(r):
    n, T = r.choice([0.5, 1, 2, 4, 5, 10]), r.choice([273, 300, 400, 500, 600])
    V = r.choice([4.1, 8.2, 16.4, 24.6, 41])
    P = n * 0.082 * T / V
    if abs(P * 100 - round(P * 100)) > 1e-6:
        return None
    return montar(f"Considere R = 0,082 atm·L/(mol·K). Um recipiente de {br(V, 1)} L contém {br(n, 1)} mol de um gás ideal a {T} K. "
                  f"A pressão do gás é de", f"{br(P, 2)} atm",
                  [f"{br(x, 2)} atm" for x in (n * 0.082 * (T - 273) / V if T != 273 else P + 1, P * 2, P / 2, n * T / V, n * 0.082 * T * V / 100)],
                  numerica=num, rnd=r)


@modelo("quimica", "quimica_ambiental", "poluicao", "medio")
def q_ppm(r):
    mg, L = r.choice([0.5, 1, 2, 5, 10, 20, 50]), r.choice([1, 2, 5, 10, 100])
    ppm = mg / L
    return montar(f"Uma análise encontrou {br(mg, 1)} mg de um contaminante em {L} L de água. Considerando a densidade da água "
                  f"1 kg/L, a concentração do contaminante é de", f"{br(ppm, 2)} ppm",
                  [f"{br(x, 2)} ppm" for x in (mg * L, ppm * 1000, ppm / 1000, ppm * 10, L / mg)], numerica=num, rnd=r)


@modelo("quimica", "quimica_geral", "reacoes_quimicas", "facil")
def q_lavoisier(r):
    a, b = r.choice(range(2, 101)), r.choice(range(2, 101))
    return montar(f"Em um sistema fechado, {a} g de um reagente reagem completamente com {b} g de outro, formando um único produto. "
                  f"De acordo com a Lei de Lavoisier, a massa de produto formada é de", f"{a + b} g",
                  [f"{x} g" for x in (abs(a - b) or a + 1, a * b, max(a, b), (a + b) // 2, a + b + 10)], numerica=num, rnd=r)


FUNCOES_ORG = [("CH3–OH", "álcool"), ("CH3–COOH", "ácido carboxílico"), ("CH3–CHO", "aldeído"), ("CH3–CO–CH3", "cetona"),
               ("CH3–O–CH3", "éter"), ("CH3–COO–CH3", "éster"), ("CH3–NH2", "amina"), ("CH3–CONH2", "amida"),
               ("C6H5–OH", "fenol"), ("CH3–CH3", "hidrocarboneto (alcano)"), ("CH2=CH2", "hidrocarboneto (alceno)"),
               ("CH3–Cl", "haleto orgânico")]


@modelo("quimica", "quimica_organica", "funcoes_organicas", "medio")
def q_funcao_org(r):
    if r.random() < 0.6:
        return tabela_pareada(r, FUNCOES_ORG, 0, 1, "O composto de fórmula {x} pertence à função orgânica")
    return associacao_multipla(r, FUNCOES_ORG, "Assinale a alternativa que associa corretamente cada fórmula à sua função orgânica.")


# ======================================================================= BIOLOGIA
COMP = {"A": "T", "T": "A", "C": "G", "G": "C"}
COMP_RNA = {"A": "U", "T": "A", "C": "G", "G": "C"}


@modelo("biologia", "genetica", "acidos_nucleicos", "medio")
def b_dna(r):
    s = "".join(r.choice("ATCG") for _ in range(r.choice([6, 8, 9, 10, 12])))
    tipo = r.choice(["DNA", "RNA"])
    tab = COMP if tipo == "DNA" else COMP_RNA
    corr = "".join(tab[c] for c in s)
    err = ["".join(COMP_RNA[c] for c in s) if tipo == "DNA" else "".join(COMP[c] for c in s), s, corr[::-1],
           "".join({"A": "G", "G": "A", "T": "C", "C": "T"}[c] for c in s), corr[1:] + corr[0]]
    alvo = "da fita complementar de DNA" if tipo == "DNA" else "do RNA mensageiro transcrito a partir dela"
    return montar(f"Um trecho de uma fita de DNA tem a sequência de bases {'-'.join(s)}. A sequência {alvo} é",
                  "-".join(corr), ["-".join(e) for e in err], rnd=r)


@modelo("biologia", "genetica", "acidos_nucleicos", "dificil")
def b_chargaff(r):
    a = r.choice(range(10, 41)); base = r.choice(["adenina", "timina", "citosina", "guanina"])
    if base in ("adenina", "timina"):
        resp = {"adenina": a, "timina": a, "citosina": 50 - a, "guanina": 50 - a}
    else:
        resp = {"citosina": a, "guanina": a, "adenina": 50 - a, "timina": 50 - a}
    alvo = r.choice([b for b in resp if b != base])
    return montar(f"Em uma molécula de DNA de dupla-hélice, {a}% das bases nitrogenadas são de {base}. A porcentagem de {alvo} é de",
                  f"{resp[alvo]}%", [f"{x}%" for x in (100 - a, a, 50 - a if resp[alvo] != 50 - a else a, 2 * a, 100 - 2 * a, 25)],
                  numerica=num, rnd=r)


@modelo("biologia", "citologia", "divisao_celular", "medio")
def b_divisao(r):
    org, n2 = r.choice([("ser humano", 46), ("cão", 78), ("gato", 38), ("milho", 20), ("ervilha", 14), ("mosca-das-frutas", 8),
                        ("boi", 60), ("cavalo", 64), ("galinha", 78), ("chimpanzé", 48)])
    tipo = r.choice(["mitose", "meiose"])
    res = n2 if tipo == "mitose" else n2 // 2
    cel = "cada célula-filha" if tipo == "mitose" else "cada gameta"
    return montar(f"As células somáticas de um(a) {org} têm {n2} cromossomos. Ao final da {tipo}, {cel} terá",
                  f"{res} cromossomos", [f"{x} cromossomos" for x in (n2 // 2 if tipo == "mitose" else n2, n2 * 2, n2 // 4, n2 + 2, n2 // 2 + 1)],
                  numerica=num, rnd=r)


SANGUE = {"A": {"A", "AB"}, "B": {"B", "AB"}, "AB": {"AB"}, "O": {"A", "B", "AB", "O"}}


@modelo("biologia", "fisiologia_humana", "imunologia", "medio")
def b_sangue(r):
    doador = r.choice(list(SANGUE))
    pode = sorted(SANGUE[doador])
    nao = sorted(set(SANGUE) - SANGUE[doador])
    if not nao:
        return montar(f"No sistema ABO, considerando apenas a compatibilidade das hemácias, uma pessoa do tipo {doador} pode doar para",
                      "A, B, AB e O", ["apenas O", "apenas A e B", "apenas AB", "apenas A, B e AB", "apenas A e O"], rnd=r)
    corr = ", ".join(pode)
    return montar(f"No sistema ABO, considerando apenas a compatibilidade das hemácias, uma pessoa do tipo {doador} pode doar sangue para pessoas do(s) tipo(s)",
                  corr, [", ".join(x) for x in (sorted(set(SANGUE)), ["O"], sorted(nao), sorted(set(pode) | {"O"}) if "O" not in pode else ["AB"], ["A", "B"])],
                  rnd=r)


VITAMINAS = [("vitamina A", "visão e saúde da pele"), ("vitamina C", "síntese de colágeno e defesa contra o escorbuto"),
             ("vitamina D", "absorção de cálcio e formação dos ossos"), ("vitamina K", "coagulação do sangue"),
             ("vitamina B12", "formação de hemácias e funcionamento do sistema nervoso"), ("ferro", "formação da hemoglobina"),
             ("iodo", "produção de hormônios da tireoide"), ("cálcio", "formação de ossos e dentes")]


@modelo("biologia", "fisiologia_humana", "sistemas_do_corpo", "facil")
def b_vitamina(r):
    if r.random() < 0.6:
        return tabela_pareada(r, VITAMINAS, 0, 1, "Na alimentação humana, o nutriente {x} está associado principalmente à")
    return associacao_multipla(r, VITAMINAS, "Assinale a alternativa que associa corretamente nutrientes às suas funções no organismo.")


# ======================================================================= GEOGRAFIA / HISTÓRIA / HUMANAS
@modelo("geografia", "geografia_fisica", "cartografia", "medio")
def g_escala_inversa(r):
    cm, km = r.choice(range(2, 21)), r.choice([1, 2, 5, 10, 20, 50, 100, 200, 500])
    e = km * 100000 / cm
    if e % 1:
        return None
    return montar(f"Em um mapa, {cm} cm representam {km} km no terreno. A escala numérica desse mapa é",
                  f"1 : {br(e)}", [f"1 : {br(x)}" for x in (e / 10, e * 10, km * 1000 / cm, e / 100, cm * km * 1000)],
                  numerica=lambda s: num(s.split(": ")[1]), rnd=r)


@modelo("geografia", "geografia_fisica", "clima", "facil")
def g_amplitude(r):
    mx, mn = r.choice(range(-5, 46)), r.choice(range(-20, 31))
    if mn >= mx:
        return None
    return montar(f"Em um dia, a temperatura máxima registrada em uma cidade foi de {mx} °C e a mínima, de {mn} °C. "
                  f"A amplitude térmica desse dia foi de", f"{mx - mn} °C",
                  [f"{x} °C" for x in (mx + mn, abs(mx) - abs(mn) if abs(mx) - abs(mn) != mx - mn else mx, (mx + mn) // 2, mx, mx - mn + 2)],
                  numerica=lambda s: float(s.split()[0].replace("−", "-")), rnd=r)


ORGANISMOS = [("ONU", "manutenção da paz e da segurança internacionais"), ("OMC", "regulação do comércio entre países"),
              ("OMS", "coordenação de ações internacionais de saúde"), ("FMI", "estabilidade financeira e empréstimos a países em crise"),
              ("OTAN", "aliança militar entre países da América do Norte e da Europa"), ("Mercosul", "integração econômica de países sul-americanos"),
              ("Unesco", "educação, ciência e cultura"), ("OPEP", "coordenação da produção de petróleo de países exportadores")]


@modelo("geografia", "geografia_humana", "geopolitica", "medio")
def g_organismo(r):
    if r.random() < 0.6:
        return tabela_pareada(r, ORGANISMOS, 0, 1, "A principal finalidade do(a) {x} é a")
    return associacao_multipla(r, ORGANISMOS, "Assinale a alternativa que associa corretamente organismos internacionais e suas finalidades.")


PRESIDENTES = [("Deodoro da Fonseca", "Primeira República"), ("Floriano Peixoto", "Primeira República"), ("Campos Sales", "Primeira República"),
               ("Washington Luís", "Primeira República"), ("Eurico Gaspar Dutra", "República Democrática (1946–1964)"),
               ("Juscelino Kubitschek", "República Democrática (1946–1964)"), ("João Goulart", "República Democrática (1946–1964)"),
               ("Castelo Branco", "Ditadura Militar"), ("Emílio Médici", "Ditadura Militar"), ("Ernesto Geisel", "Ditadura Militar"),
               ("João Figueiredo", "Ditadura Militar"), ("José Sarney", "Nova República"), ("Fernando Collor", "Nova República")]
REVOLTAS = [("Cabanagem", "Período Regencial"), ("Balaiada", "Período Regencial"), ("Sabinada", "Período Regencial"),
            ("Revolução Farroupilha", "Período Regencial"), ("Revolta dos Malês", "Período Regencial"),
            ("Conjuração Baiana", "Período Colonial"), ("Inconfidência Mineira", "Período Colonial"), ("Guerra dos Emboabas", "Período Colonial"),
            ("Revolta da Armada", "Primeira República"), ("Guerra do Contestado", "Primeira República"), ("Revolta da Vacina", "Primeira República"),
            ("Revolta da Chibata", "Primeira República"), ("Intentona Comunista", "Era Vargas"), ("Revolução Constitucionalista", "Era Vargas")]


@modelo("historia", "historia_do_brasil", "republica_velha", "medio")
def h_presidente(r):
    p = r.choice(PRESIDENTES); pers = sorted({x[1] for x in PRESIDENTES})
    return montar(f"{p[0]} governou o Brasil durante o período conhecido como", p[1], [x for x in r.sample(pers, len(pers)) if x != p[1]], rnd=r)


@modelo("historia", "historia_do_brasil", "imperio", "medio")
def h_revolta(r):
    if r.random() < 0.5:
        v = r.choice(REVOLTAS); pers = sorted({x[1] for x in REVOLTAS} | {"Ditadura Militar", "Nova República"})
        return montar(f"O movimento conhecido como {v[0]} teve início durante o(a)", v[1], [x for x in r.sample(pers, len(pers)) if x != v[1]], rnd=r)
    return associacao_multipla(r, REVOLTAS, "Assinale a alternativa que associa corretamente revoltas e movimentos ao período em que ocorreram.")


ESCOLAS_FILO = [("pré-socráticos", "busca do princípio (arché) de todas as coisas"), ("sofistas", "relativismo e ensino da retórica"),
                ("estoicismo", "aceitação serena do destino e domínio das paixões"), ("escolástica", "uso da razão para fundamentar a fé cristã"),
                ("racionalismo", "a razão como principal fonte de conhecimento"), ("empirismo", "a experiência sensível como origem do conhecimento"),
                ("iluminismo", "defesa da razão, da liberdade e crítica ao absolutismo"), ("existencialismo", "liberdade e responsabilidade do indivíduo diante da existência"),
                ("utilitarismo", "a ação correta é a que produz maior bem-estar para o maior número")]


@modelo("filosofia", "filosofia", "moderna", "medio")
def fi_escola(r):
    if r.random() < 0.5:
        return tabela_pareada(r, ESCOLAS_FILO, 1, 0, "A ideia de que “{x}” caracteriza o(a)")
    return associacao_multipla(r, ESCOLAS_FILO, "Assinale a alternativa que associa corretamente correntes filosóficas e suas ideias centrais.")


CONCEITOS_SOC = [("etnocentrismo", "julgar outras culturas a partir dos valores da própria cultura"),
                 ("relativismo cultural", "compreender cada cultura a partir de seus próprios valores"),
                 ("mobilidade social", "mudança de posição de indivíduos ou grupos na estrutura social"),
                 ("socialização", "processo pelo qual o indivíduo aprende normas e valores da sociedade"),
                 ("estratificação social", "divisão da sociedade em camadas hierarquizadas"),
                 ("aculturação", "transformações culturais resultantes do contato entre culturas diferentes"),
                 ("anomia", "enfraquecimento das normas sociais que orientam o comportamento"),
                 ("alienação", "estranhamento do trabalhador em relação ao produto e ao processo de seu trabalho"),
                 ("cidadania", "conjunto de direitos civis, políticos e sociais e de deveres dos membros de uma sociedade"),
                 ("indústria cultural", "produção da cultura como mercadoria em larga escala")]


@modelo("sociologia", "sociologia", "cultura_e_identidade", "medio")
def so_conceito2(r):
    if r.random() < 0.6:
        return tabela_pareada(r, CONCEITOS_SOC, 1, 0, "Nas Ciências Sociais, o ato ou processo de {x} recebe o nome de")
    return associacao_multipla(r, CONCEITOS_SOC, "Assinale a alternativa que associa corretamente conceitos sociológicos e seus significados.")


# ======================================================================= LINGUAGENS
CLASSES = [("rapidamente", "advérbio"), ("felicidade", "substantivo"), ("bonito", "adjetivo"), ("correr", "verbo"),
           ("nós", "pronome"), ("sobre", "preposição"), ("porém", "conjunção"), ("três", "numeral"), ("ai!", "interjeição"),
           ("os", "artigo"), ("amizade", "substantivo"), ("cansado", "adjetivo"), ("ontem", "advérbio"), ("entre", "preposição"),
           ("aquele", "pronome"), ("pois", "conjunção"), ("estudar", "verbo"), ("primeiro", "numeral")]
VARIACAO = [("“Nós vai chegar mais tarde.”", "variação social (diastrática)"), ("“Bah, tchê, que frio!”", "variação regional (diatópica)"),
            ("“Vossa mercê está servido?”", "variação histórica (diacrônica)"), ("“Prezado senhor, venho por meio desta...”", "registro formal"), ("“Uai, sô, cê vem?”", "variação regional (diatópica)")]


@modelo("lingua_portuguesa", "gramatica", "morfologia", "facil")
def p_classe(r):
    w, c = r.choice(CLASSES); outras = sorted({x[1] for x in CLASSES} - {c})
    if r.random() < 0.6:
        return montar(f"Na frase em que aparece em seu uso mais comum, a palavra “{w}” pertence à classe gramatical dos(as)", c, r.sample(outras, len(outras)), rnd=r)
    return associacao_multipla(r, CLASSES, "Assinale a alternativa que associa corretamente palavras e classes gramaticais, em seu uso mais comum.")


@modelo("lingua_portuguesa", "gramatica", "variacao_linguistica", "medio")
def p_variacao(r):
    f, t = r.choice(VARIACAO); outros = sorted({x[1] for x in VARIACAO} - {t}) + ["linguagem técnico-científica"]
    return montar(f"O enunciado {f} é um exemplo de", t, r.sample(outros, len(outros)), rnd=r)


OBRAS2 = [("O Primo Basílio", "Eça de Queirós", "Realismo"), ("Senhora", "José de Alencar", "Romantismo"),
          ("A Moreninha", "Joaquim Manuel de Macedo", "Romantismo"), ("O Mulato", "Aluísio Azevedo", "Naturalismo"),
          ("Canaã", "Graça Aranha", "Pré-Modernismo"), ("Libertinagem", "Manuel Bandeira", "Modernismo (1ª fase)"),
          ("Fogo Morto", "José Lins do Rego", "Modernismo (2ª fase)"), ("São Bernardo", "Graciliano Ramos", "Modernismo (2ª fase)"),
          ("Laços de Família", "Clarice Lispector", "Modernismo (3ª fase)"), ("Sagarana", "Guimarães Rosa", "Modernismo (3ª fase)"),
          ("O Auto da Compadecida", "Ariano Suassuna", "Modernismo (3ª fase)"), ("Mensagem", "Fernando Pessoa", "Modernismo português")]


@modelo("literatura", "literatura", "analise_de_obras", "medio")
def l_obras2(r):
    from .templates import OBRAS
    todas = OBRAS + OBRAS2
    o = r.choice(OBRAS2)
    if r.random() < 0.5:
        return montar(f"A obra “{o[0]}” é de autoria de", o[1], [x for x in r.sample(sorted({t[1] for t in todas}), 20) if x != o[1]], rnd=r)
    return montar(f"“{o[0]}”, de {o[1]}, está ligada ao", o[2], [x for x in r.sample(sorted({t[2] for t in todas}), 12) if x != o[2]], rnd=r)


VERBOS_EN = [("go", "went"), ("eat", "ate"), ("see", "saw"), ("write", "wrote"), ("take", "took"), ("buy", "bought"),
             ("think", "thought"), ("speak", "spoke"), ("drink", "drank"), ("begin", "began"), ("teach", "taught"), ("find", "found"),
             ("make", "made"), ("give", "gave"), ("run", "ran"), ("know", "knew")]


@modelo("lingua_estrangeira", "ingles", "compreensao_textual", "facil")
def e_irregulares(r):
    v, p = r.choice(VERBOS_EN)
    return montar(f"O passado simples (simple past) do verbo irregular inglês “to {v}” é", p,
                  [v + "ed", v + "d" if not v.endswith("e") else v + "ed", r.choice([x[1] for x in VERBOS_EN if x[1] != p]),
                   v + "s", v + "ing", r.choice([x[1] for x in VERBOS_EN if x[1] != p])], rnd=r)


TEC_FUNCOES = [("roteador", "distribuir a conexão de internet entre os dispositivos de uma rede"),
               ("navegador", "acessar e exibir páginas da web"), ("sistema operacional", "gerenciar o hardware e os programas de um computador"),
               ("antivírus", "detectar e remover programas maliciosos"), ("planilha eletrônica", "organizar dados em tabelas e fazer cálculos"),
               ("editor de texto", "criar e formatar documentos escritos"), ("mecanismo de busca", "localizar páginas na internet a partir de palavras-chave"),
               ("servidor", "fornecer serviços ou dados a outros computadores de uma rede")]


@modelo("tecnologias_da_comunicacao", "tecnologias_da_comunicacao", "midias_digitais", "facil")
def t_funcoes(r):
    if r.random() < 0.6:
        return tabela_pareada(r, TEC_FUNCOES, 1, 0, "A ferramenta ou o componente utilizado para {x} é o(a)")
    return associacao_multipla(r, TEC_FUNCOES, "Assinale a alternativa que associa corretamente recursos tecnológicos e suas funções.")


INSTRUMENTOS = [("violino", "cordas friccionadas"), ("violão", "cordas dedilhadas"), ("flauta", "sopro (madeiras)"), ("trompete", "sopro (metais)"),
                ("tambor", "percussão (membrana)"), ("piano", "teclado com cordas percutidas"), ("berimbau", "cordas percutidas"),
                ("saxofone", "sopro (madeiras, com palheta)"), ("xilofone", "percussão (lâminas)")]


@modelo("artes", "artes", "musica", "facil")
def a_instrumento(r):
    if r.random() < 0.6:
        return tabela_pareada(r, INSTRUMENTOS, 0, 1, "Quanto à forma de produção do som, o instrumento {x} é classificado como de")
    return associacao_multipla(r, INSTRUMENTOS, "Assinale a alternativa que associa corretamente instrumentos musicais e sua classificação.")


MANIFESTACOES = [("frevo", "Pernambuco"), ("bumba meu boi", "Maranhão"), ("congada", "Minas Gerais"), ("fandango caiçara", "litoral de São Paulo e Paraná"),
                 ("maracatu", "Pernambuco"), ("carimbó", "Pará"), ("chula", "Rio Grande do Sul"), ("samba de roda", "Recôncavo Baiano"),
                 ("cavalo-marinho", "Zona da Mata pernambucana e paraibana"), ("boi-bumbá", "Parintins (Amazonas)")]


@modelo("artes", "artes", "danca_e_teatro", "medio")
def a_manifestacao(r):
    m = r.choice([x for x in MANIFESTACOES if x[1] != "Pernambuco"] + [("frevo", "Pernambuco")])
    outros = sorted({x[1] for x in MANIFESTACOES} - {m[1]})
    return montar(f"A manifestação cultural conhecida como {m[0]} é tradicionalmente associada a(o)", m[1], r.sample(outros, len(outros)), rnd=r)


CAPACIDADES = [("corrida de 100 metros", "velocidade"), ("maratona", "resistência aeróbia"), ("levantamento de peso", "força"),
               ("ginástica rítmica", "flexibilidade"), ("slalom no esqui", "agilidade"), ("tiro com arco", "precisão"),
               ("ciclismo de estrada", "resistência aeróbia"), ("salto em altura", "potência (força explosiva)")]


@modelo("educacao_fisica", "educacao_fisica", "praticas_corporais", "medio")
def ef_capacidade(r):
    e, c = r.choice(CAPACIDADES); outros = sorted({x[1] for x in CAPACIDADES} - {c}) + ["equilíbrio"]
    return montar(f"A capacidade física predominante em uma prova de {e} é a", c, r.sample(outros, len(outros)), rnd=r)
