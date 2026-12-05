"""Classificação ampliada das questões autorais: competência e habilidade da Matriz de Referência do ENEM,
tipo de raciocínio e pré-requisitos — por regra, a partir do modelo que gerou a questão (custo zero).

Formato dos códigos: ENEM:<área>:C<n> e ENEM:<área>:H<n> (MT, CN, CH, LC).
A atribuição de habilidade é uma regra fixa por modelo (confiança 0,8): revisar por amostragem antes de publicar.
"""
from __future__ import annotations

# modelo → (área, competência, habilidade, tipo de raciocínio, pré-requisitos)
M = {
    # Matemática
    "m_desconto": ("MT", 1, 3, "calculo", ["porcentagem"]),
    "m_aumentos_sucessivos": ("MT", 1, 3, "calculo", ["porcentagem", "fator multiplicativo"]),
    "m_juros_simples": ("MT", 1, 3, "calculo", ["porcentagem", "juros simples"]),
    "m_juros_compostos": ("MT", 5, 21, "calculo", ["porcentagem", "potenciação", "juros compostos"]),
    "m_variacao": ("MT", 1, 3, "calculo", ["porcentagem", "variação percentual"]),
    "m_regra_de_tres": ("MT", 4, 16, "calculo", ["razão e proporção", "regra de três simples"]),
    "m_regra_de_tres_inversa": ("MT", 4, 16, "calculo", ["grandezas inversamente proporcionais"]),
    "m_divisao_proporcional": ("MT", 4, 16, "calculo", ["razão e proporção", "divisão proporcional"]),
    "m_media": ("MT", 7, 27, "calculo", ["média aritmética"]),
    "m_mediana": ("MT", 7, 27, "calculo", ["ordenação de dados", "mediana"]),
    "m_amplitude": ("MT", 7, 27, "calculo", ["medidas de dispersão"]),
    "m_funcao_afim": ("MT", 5, 21, "modelagem", ["função afim"]),
    "m_vertice": ("MT", 5, 21, "modelagem", ["função quadrática", "vértice da parábola"]),
    "m_equacao": ("MT", 5, 21, "calculo", ["equação do 1º grau"]),
    "m_sistema": ("MT", 5, 21, "modelagem", ["sistemas lineares 2×2"]),
    "m_area_custo": ("MT", 2, 8, "calculo", ["área do retângulo"]),
    "m_circulo": ("MT", 2, 8, "calculo", ["área e comprimento da circunferência"]),
    "m_volume": ("MT", 3, 12, "calculo", ["volume do paralelepípedo", "conversão m³–L"]),
    "m_pitagoras": ("MT", 2, 8, "calculo", ["teorema de Pitágoras"]),
    "m_pa": ("MT", 1, 2, "calculo", ["progressão aritmética"]),
    "m_pg": ("MT", 1, 2, "calculo", ["progressão geométrica", "potenciação"]),
    "m_prob_urna": ("MT", 7, 28, "calculo", ["probabilidade clássica", "frações"]),
    "m_comb": ("MT", 1, 2, "calculo", ["princípio fundamental da contagem", "combinação simples"]),
    "m_anagramas": ("MT", 1, 2, "calculo", ["fatorial", "permutação com repetição"]),
    "m_escala": ("MT", 3, 11, "calculo", ["escala", "conversão de unidades de comprimento"]),
    "m_vazao": ("MT", 3, 12, "calculo", ["vazão", "conversão de tempo"]),
    "m_unidades": ("MT", 3, 10, "calculo", ["conversão de unidades"]),
    "m_mmc": ("MT", 1, 3, "calculo", ["múltiplos", "MMC"]),
    # Física
    "f_vm": ("CN", 6, 20, "calculo", ["velocidade média"]),
    "f_torricelli": ("CN", 6, 20, "calculo", ["MUV", "equação de Torricelli", "conversão km/h–m/s"]),
    "f_queda": ("CN", 6, 20, "calculo", ["queda livre", "MUV"]),
    "f_mru_tempo": ("CN", 6, 20, "calculo", ["movimento uniforme"]),
    "f_newton": ("CN", 6, 20, "calculo", ["2ª Lei de Newton"]),
    "f_ec": ("CN", 6, 23, "calculo", ["energia cinética"]),
    "f_ep": ("CN", 6, 23, "calculo", ["energia potencial gravitacional"]),
    "f_trabalho": ("CN", 6, 23, "calculo", ["trabalho de uma força"]),
    "f_potencia_mec": ("CN", 6, 23, "calculo", ["trabalho", "potência mecânica"]),
    "f_consumo": ("CN", 2, 5, "calculo", ["potência elétrica", "kWh", "conversão W–kW"]),
    "f_ohm": ("CN", 2, 5, "calculo", ["1ª Lei de Ohm"]),
    "f_serie_paralelo": ("CN", 2, 5, "calculo", ["associação de resistores"]),
    "f_carga": ("CN", 6, 21, "calculo", ["corrente elétrica", "carga elétrica"]),
    "f_potencia_eletrica": ("CN", 2, 5, "calculo", ["potência elétrica"]),
    "f_calor": ("CN", 6, 21, "calculo", ["calor sensível", "calorimetria"]),
    "f_dilatacao": ("CN", 6, 21, "calculo", ["dilatação linear", "notação científica"]),
    "f_densidade": ("CN", 5, 18, "calculo", ["densidade"]),
    "f_pressao": ("CN", 6, 20, "calculo", ["pressão"]),
    "f_onda": ("CN", 1, 1, "calculo", ["equação fundamental da ondulatória"]),
    "f_eco": ("CN", 1, 1, "calculo", ["velocidade do som", "reflexão de ondas"]),
    # Química
    "q_massa_molar": ("CN", 7, 24, "calculo", ["massa atômica", "fórmula molecular"]),
    "q_mols": ("CN", 7, 24, "calculo", ["massa molar", "quantidade de matéria"]),
    "q_percentual": ("CN", 7, 24, "calculo", ["massa molar", "composição centesimal"]),
    "q_conc_comum": ("CN", 7, 25, "calculo", ["concentração comum"]),
    "q_molaridade": ("CN", 7, 25, "calculo", ["massa molar", "concentração em mol/L"]),
    "q_diluicao": ("CN", 7, 25, "calculo", ["diluição de soluções"]),
    "q_ppm": ("CN", 3, 10, "calculo", ["concentração em ppm"]),
    "q_ph": ("CN", 7, 24, "calculo", ["logaritmo de base 10", "pH e pOH"]),
    "q_meia_vida": ("CN", 7, 25, "calculo", ["meia-vida", "potências de 2"]),
    "q_gas_ideal": ("CN", 7, 25, "calculo", ["equação de Clapeyron"]),
    "q_lavoisier": ("CN", 7, 25, "conceito", ["Lei de Lavoisier"]),
    "q_particulas": ("CN", 7, 24, "conceito", ["número atômico", "número de massa"]),
    "q_simbolo": ("CN", 7, 24, "memorizacao", ["tabela periódica"]),
    "q_funcao_org": ("CN", 7, 24, "conceito", ["grupos funcionais orgânicos"]),
    # Biologia
    "b_mendel": ("CN", 4, 13, "calculo", ["1ª Lei de Mendel", "quadro de Punnett", "probabilidade"]),
    "b_dna": ("CN", 4, 13, "conceito", ["pareamento de bases", "transcrição"]),
    "b_chargaff": ("CN", 4, 13, "calculo", ["regra de Chargaff"]),
    "b_divisao": ("CN", 4, 13, "conceito", ["mitose", "meiose", "ploidia"]),
    "b_energia": ("CN", 8, 28, "calculo", ["níveis tróficos", "fluxo de energia"]),
    "b_organela": ("CN", 4, 14, "conceito", ["organelas celulares"]),
    "b_doenca": ("CN", 8, 30, "conceito", ["agentes etiológicos", "formas de transmissão"]),
    "b_bioma": ("CN", 8, 28, "conceito", ["biomas brasileiros"]),
    "b_sangue": ("CN", 4, 14, "conceito", ["sistema ABO", "antígenos e anticorpos"]),
    "b_vitamina": ("CN", 4, 14, "conceito", ["nutrientes", "vitaminas e sais minerais"]),
    # História
    "h_periodo": ("CH", 1, 1, "conceito", ["periodização da história do Brasil"]),
    "h_ordem": ("CH", 1, 1, "conceito", ["cronologia"]),
    "h_seculo": ("CH", 1, 1, "calculo", ["contagem de séculos", "algarismos romanos"]),
    "h_presidente": ("CH", 3, 11, "memorizacao", ["periodização da república brasileira"]),
    "h_revolta": ("CH", 3, 15, "conceito", ["revoltas e movimentos sociais no Brasil"]),
    # Geografia
    "g_capital": ("CH", 2, 6, "memorizacao", ["divisão político-administrativa do Brasil"]),
    "g_regiao": ("CH", 2, 6, "memorizacao", ["regiões do IBGE"]),
    "g_fuso": ("CH", 2, 6, "calculo", ["fusos horários", "UTC"]),
    "g_densidade": ("CH", 4, 18, "calculo", ["densidade demográfica"]),
    "g_clima": ("CH", 6, 27, "conceito", ["climas do Brasil"]),
    "g_escala_inversa": ("CH", 2, 6, "calculo", ["escala cartográfica"]),
    "g_amplitude": ("CH", 6, 27, "calculo", ["amplitude térmica"]),
    "g_organismo": ("CH", 2, 7, "conceito", ["organismos internacionais", "geopolítica"]),
    # Filosofia / Sociologia
    "fi_conceito": ("CH", 5, 23, "conceito", ["história da filosofia"]),
    "fi_escola": ("CH", 1, 3, "conceito", ["correntes filosóficas"]),
    "so_conceito": ("CH", 5, 24, "conceito", ["teoria sociológica clássica e brasileira"]),
    "so_conceito2": ("CH", 1, 5, "conceito", ["conceitos básicos de sociologia"]),
    # Língua portuguesa / literatura
    "p_conectivo": ("LC", 6, 18, "conceito", ["conjunções", "relações lógico-semânticas"]),
    "p_conectivos_assoc": ("LC", 6, 18, "conceito", ["conjunções", "relações lógico-semânticas"]),
    "p_lacuna": ("LC", 6, 18, "interpretacao", ["conjunções", "coesão textual"]),
    "p_figura": ("LC", 6, 18, "interpretacao", ["figuras de linguagem"]),
    "p_figuras_assoc": ("LC", 6, 18, "interpretacao", ["figuras de linguagem"]),
    "p_funcao": ("LC", 6, 19, "conceito", ["funções da linguagem"]),
    "p_classe": ("LC", 8, 27, "conceito", ["classes gramaticais"]),
    "p_variacao": ("LC", 8, 25, "interpretacao", ["variação linguística"]),
    "l_autor": ("LC", 5, 15, "memorizacao", ["escolas literárias", "autores brasileiros"]),
    "l_escola": ("LC", 5, 15, "conceito", ["escolas literárias"]),
    "l_obras2": ("LC", 5, 15, "memorizacao", ["escolas literárias", "autores de língua portuguesa"]),
    # Língua estrangeira
    "e_ingles": ("LC", 2, 6, "conceito", ["vocabulário", "falsos cognatos"]),
    "e_ingles_assoc": ("LC", 2, 6, "conceito", ["vocabulário", "falsos cognatos"]),
    "e_espanhol": ("LC", 2, 6, "conceito", ["vocabulário", "heterossemânticos"]),
    "e_espanhol_assoc": ("LC", 2, 6, "conceito", ["vocabulário", "heterossemânticos"]),
    "e_irregulares": ("LC", 2, 6, "memorizacao", ["simple past", "verbos irregulares"]),
    # Artes / Ed. Física / Tecnologias
    "a_mov": ("LC", 4, 13, "conceito", ["história da arte"]),
    "a_artista": ("LC", 4, 13, "memorizacao", ["história da arte"]),
    "a_caract_assoc": ("LC", 4, 13, "conceito", ["história da arte"]),
    "a_instrumento": ("LC", 4, 12, "conceito", ["classificação dos instrumentos musicais"]),
    "a_manifestacao": ("LC", 4, 14, "memorizacao", ["manifestações da cultura popular brasileira"]),
    "ef_esporte": ("LC", 3, 11, "memorizacao", ["regras de esportes coletivos"]),
    "ef_esporte_assoc": ("LC", 3, 11, "memorizacao", ["regras de esportes coletivos"]),
    "ef_capacidade": ("LC", 3, 10, "conceito", ["capacidades físicas"]),
    "ef_imc": ("LC", 3, 10, "calculo", ["IMC", "potenciação"]),
    "ef_imc2": ("LC", 3, 10, "calculo", ["IMC", "potenciação"]),
    "ef_fcmax": ("LC", 3, 10, "calculo", ["frequência cardíaca", "porcentagem"]),
    "t_termo": ("LC", 9, 28, "conceito", ["cidadania digital", "segurança da informação"]),
    "t_funcoes": ("LC", 9, 29, "conceito", ["recursos tecnológicos"]),
}


def enriquecer(cls: dict | None, modelo: str) -> dict:
    cls = dict(cls or {})
    x = M.get(modelo)
    if not x:
        return cls
    area, c, h, raciocinio, pre = x
    cls["competencias"] = sorted(set(cls.get("competencias") or []) | {f"ENEM:{area}:C{c}"})
    cls["habilidades"] = sorted(set(cls.get("habilidades") or []) | {f"ENEM:{area}:H{h}"})
    cls["tipo_raciocinio"] = [raciocinio]
    cls["prerequisitos"] = pre
    cls["modelo"] = "regra:modelo_gerador→matriz_enem"
    cls["confianca"] = 0.8
    return cls
