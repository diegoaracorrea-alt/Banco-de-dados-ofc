"""Lote piloto de questões AUTORAIS (escritas nesta sessão), no padrão ENEM, para avaliar o estilo antes de escalar.
Cálculos conferidos em Python (ver conferir()). Status inicial: revisão humana (nenhuma questão nova vai ao ar sem olho humano).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ..models import Alternativa, Classificacao, Dificuldade, Questao, StatusValidacao

P = []


def q(caminho, dif, enunciado, alts, gab, resolucao, apoio=None, hab=None):
    P.append(dict(caminho=caminho, dif=dif, enunciado=enunciado, alts=alts, gab=gab, resolucao=resolucao, apoio=apoio, hab=hab))


# ------------------------------------------------------------------ MATEMÁTICA
q("matematica/matematica/aritmetica/porcentagem", "medio",
  "Um aplicativo de transporte calcula o preço de uma corrida somando uma tarifa fixa de R$ 5,00 a R$ 1,80 por "
  "quilômetro rodado. Em horário de pico, o valor total obtido é multiplicado por 1,25. Uma pessoa fez uma corrida "
  "de 8 km em horário de pico.\nQual foi o valor pago por essa corrida?",
  ["R$ 19,40.", "R$ 23,00.", "R$ 24,25.", "R$ 24,40.", "R$ 26,25."], "C",
  "Sem acréscimo: 5,00 + 1,80 × 8 = 19,40. No pico: 19,40 × 1,25 = 24,25. B aplica o fator só aos quilômetros; "
  "A ignora o fator; D soma 5 em vez de multiplicar por 1,25.", hab="H16")
q("matematica/matematica/probabilidade_e_combinatoria/principio_fundamental_da_contagem", "medio",
  "Um banco exige que a senha numérica do aplicativo tenha 4 algarismos, todos distintos, e que o primeiro "
  "algarismo seja diferente de zero.\nQuantas senhas diferentes podem ser criadas seguindo essas regras?",
  ["3 024", "4 536", "5 040", "9 000", "10 000"], "B",
  "1º algarismo: 9 opções (1 a 9). 2º: 9 (inclui o zero, exclui o já usado). 3º: 8. 4º: 7. Total 9·9·8·7 = 4 536. "
  "C esquece a restrição do zero; A exclui o zero de todas as posições; D e E ignoram a distinção.", hab="H2")

# ------------------------------------------------------------------ FÍSICA
q("ciencias_da_natureza/fisica/mecanica/cinematica", "medio",
  "Em um teste de segurança, um carro trafega a 72 km/h em pista reta quando o motorista aciona os freios. O veículo "
  "para completamente após percorrer 40 m, com desaceleração constante.\nO módulo da desaceleração do carro, em m/s², foi de",
  ["2,5.", "5,0.", "10,0.", "20,0.", "64,8."], "B",
  "72 km/h = 20 m/s. Torricelli: 0 = 20² − 2·a·40 → a = 400/80 = 5,0 m/s². E usa 72 sem converter (72²/80); "
  "A usa 4·d no denominador em vez de 2·d; D confunde velocidade com aceleração.", hab="H20")
q("ciencias_da_natureza/fisica/eletricidade/potencia_e_consumo", "facil",
  "Em uma residência, um chuveiro elétrico de potência 5 500 W fica ligado, em média, 20 minutos por dia. "
  "A companhia de energia cobra R$ 0,80 por quilowatt-hora.\nConsiderando um mês de 30 dias, o gasto com esse chuveiro é de",
  ["R$ 4,40.", "R$ 22,00.", "R$ 44,00.", "R$ 88,00.", "R$ 132,00."], "C",
  "E = 5,5 kW × (1/3) h × 30 = 55 kWh. Custo = 55 × 0,80 = R$ 44,00. E considera 1 h por dia; A divide o resultado "
  "por 10 (erro de vírgula); B usa 10 minutos por dia.", hab="H6")

# ------------------------------------------------------------------ QUÍMICA
q("ciencias_da_natureza/quimica/fisico_quimica/estequiometria", "medio",
  "O etanol é usado como combustível automotivo. Sua combustão completa é representada por\n"
  "C2H5OH + 3 O2 → 2 CO2 + 3 H2O\nDados: massas molares (g/mol): C = 12; H = 1; O = 16.\n"
  "A massa de gás carbônico liberada na combustão completa de 23 kg de etanol é de",
  ["22 kg.", "44 kg.", "46 kg.", "88 kg.", "132 kg."], "B",
  "M(etanol) = 46 g/mol; M(CO2) = 44 g/mol. 46 g de etanol → 2 × 44 = 88 g de CO2. 23 kg → 44 kg. "
  "A esquece o coeficiente 2; D usa a proporção para 46 kg.", hab="H25")
q("ciencias_da_natureza/quimica/fisico_quimica/solucoes", "facil",
  "Para preparar um desinfetante, um técnico transferiu 200 mL de uma solução de concentração 2,0 mol/L para um "
  "recipiente e completou o volume com água até 1,0 L.\nA concentração da solução final, em mol/L, é",
  ["0,2.", "0,4.", "1,0.", "2,0.", "10,0."], "B",
  "n = 2,0 × 0,200 = 0,40 mol; C = 0,40/1,0 = 0,4 mol/L. E multiplica em vez de dividir; D ignora a diluição.", hab="H24")

# ------------------------------------------------------------------ BIOLOGIA
q("ciencias_da_natureza/biologia/genetica/leis_de_mendel", "medio",
  "Uma doença genética rara é condicionada por um alelo recessivo autossômico. Um casal, ambos sem a doença, já tem "
  "um filho afetado e planeja ter mais uma criança.\nA probabilidade de essa próxima criança ser um menino afetado pela doença é de",
  ["1/2.", "1/4.", "1/8.", "1/16.", "3/4."], "C",
  "O filho afetado (aa) mostra que ambos os pais são Aa. P(aa) = 1/4; P(menino) = 1/2; eventos independentes: 1/8. "
  "B esquece o sexo; E é a probabilidade de não ser afetado.", hab="H13")
q("ciencias_da_natureza/biologia/evolucao/teorias_evolutivas", "medio",
  "Em um hospital, pacientes com infecção bacteriana receberam um antibiótico por poucos dias e interromperam o "
  "tratamento antes do prazo. Semanas depois, parte deles apresentou nova infecção, agora pouco sensível ao mesmo remédio.\n"
  "Do ponto de vista evolutivo, o aumento da resistência ocorreu porque o antibiótico",
  ["induziu cada bactéria a produzir defesas contra a substância.",
   "eliminou as bactérias sensíveis, favorecendo a reprodução das que já eram resistentes.",
   "provocou mutações dirigidas que tornaram as bactérias imunes.",
   "estimulou o sistema imunológico do paciente a selecionar as bactérias mais fortes.",
   "fez as bactérias se adaptarem e transmitirem a adaptação adquirida aos descendentes."], "B",
  "Seleção natural: a variação (resistência) já existia; o antibiótico apenas eliminou as sensíveis. As ideias de "
  "defesa induzida, mutação dirigida e herança do adquirido são lamarckistas; o sistema imune não é o agente seletivo aqui.", hab="H16")

# ------------------------------------------------------------------ HISTÓRIA
q("ciencias_humanas/historia/historia_do_brasil/imperio", "medio",
  "Em 1850, o Império do Brasil aprovou uma lei que determinou que as terras devolutas só poderiam ser adquiridas "
  "por meio de compra, e não mais pela simples ocupação. No mesmo ano, foi proibido o tráfico atlântico de escravizados.\n"
  "A combinação dessas medidas contribuiu, nas décadas seguintes, para",
  ["garantir lotes gratuitos aos libertos após a abolição.",
   "dificultar o acesso de libertos e imigrantes pobres à propriedade da terra.",
   "dividir os latifúndios do Nordeste entre pequenos produtores.",
   "estimular a reforma agrária promovida pelo governo imperial.",
   "extinguir o trabalho compulsório nas fazendas de café."], "B",
  "A Lei de Terras transformou a terra em mercadoria, mantendo-a concentrada quando a mão de obra escravizada começava "
  "a ser substituída. As demais alternativas descrevem efeitos opostos ou inexistentes.", hab="H15")
q("ciencias_humanas/historia/historia_geral/revolucoes", "medio",
  "Na Inglaterra dos séculos XVII e XVIII, terras antes usadas coletivamente por camponeses foram cercadas e "
  "transformadas em pastagens e propriedades privadas.\nEsse processo relaciona-se à Revolução Industrial porque",
  ["fixou os camponeses no campo, reduzindo a oferta de trabalhadores.",
   "expulsou trabalhadores rurais, que formaram mão de obra disponível para as fábricas.",
   "garantiu terras aos operários, elevando seus salários.",
   "substituiu a lã por algodão importado das colônias espanholas.",
   "impediu a formação de mercado consumidor nas cidades."], "B",
  "Os cercamentos (enclosures) geraram êxodo rural e um contingente de trabalhadores livres e sem terra, absorvido "
  "pelas fábricas. As demais invertem ou distorcem o processo.", hab="H17")

# ------------------------------------------------------------------ GEOGRAFIA
q("ciencias_humanas/geografia/geografia_fisica/clima", "facil",
  "Medições feitas em uma metrópole mostraram que, à noite, o centro da cidade chega a ficar 5 °C mais quente que "
  "os bairros arborizados da periferia.\nUm fator que explica essa diferença é a",
  ["maior altitude do centro, que aproxima a superfície do Sol.",
   "substituição da vegetação por asfalto e concreto, que absorvem calor e o liberam lentamente.",
   "presença de massas de ar polar que atingem apenas a periferia.",
   "maior umidade do ar no centro, que impede a formação de nuvens.",
   "baixa circulação de veículos nas áreas centrais."], "B",
  "Ilha de calor: superfícies impermeáveis e escuras armazenam calor, há menos evapotranspiração e mais emissão de calor "
  "por veículos e edifícios.", hab="H27")
q("ciencias_humanas/geografia/geografia_fisica/cartografia", "medio",
  "Uma estudante em Brasília (UTC−3) vai participar de uma videoconferência com colegas em Lisboa, que em dezembro "
  "segue o horário UTC+0. A reunião foi marcada para as 10 h no horário de Brasília.\nEm Lisboa, a reunião começará às",
  ["7 h.", "10 h.", "12 h.", "13 h.", "15 h."], "D",
  "Diferença de 3 fusos; Lisboa está a leste, portanto adiantada: 10 + 3 = 13 h. A subtrai em vez de somar.", hab="H6")

# ------------------------------------------------------------------ FILOSOFIA
q("ciencias_humanas/filosofia/filosofia/etica", "medio",
  "Uma pessoa pede dinheiro emprestado prometendo devolvê-lo, mesmo sabendo que não poderá pagar. Para o filósofo "
  "Immanuel Kant, essa ação é moralmente errada.\nSegundo a ética kantiana, o erro está no fato de que",
  ["a ação traz mais sofrimento do que prazer para o maior número de pessoas.",
   "a máxima de prometer falsamente não pode ser universalizada sem contradição.",
   "a pessoa desrespeitou uma tradição religiosa de sua comunidade.",
   "o resultado da ação foi prejudicial apenas para quem emprestou.",
   "a lei do Estado proíbe esse tipo de comportamento."], "B",
  "O imperativo categórico pede agir segundo máximas universalizáveis; se todos prometessem falsamente, a promessa "
  "perderia sentido. O cálculo de prazer e sofrimento é utilitarista; tradição, consequências e lei não fundamentam a moral kantiana.", hab="H23")
q("ciencias_humanas/filosofia/filosofia/antiga", "facil",
  "Na alegoria da caverna, Platão descreve prisioneiros que, acorrentados desde a infância, tomam por realidade as "
  "sombras projetadas na parede. Um deles se liberta, sai da caverna e passa a contemplar os objetos iluminados pelo Sol.\n"
  "Nessa alegoria, a saída da caverna representa a",
  ["valorização das opiniões formadas pelos sentidos.",
   "passagem do conhecimento sensível ao conhecimento das ideias.",
   "negação de qualquer possibilidade de conhecimento verdadeiro.",
   "defesa de que a verdade depende da maioria.",
   "superioridade do trabalho manual sobre o intelectual."], "B",
  "Para Platão, as sombras são o mundo sensível (opinião) e o exterior iluminado é o mundo inteligível (ideias).", hab="H1")

# ------------------------------------------------------------------ SOCIOLOGIA
q("ciencias_humanas/sociologia/sociologia/classicos", "medio",
  "Ao entrar em uma escola nova, um estudante percebe que precisa seguir regras de vestimenta, horários e formas de "
  "tratamento que existiam antes de sua chegada e que, se desrespeitadas, geram sanções.\n"
  "Para Émile Durkheim, essas regras são exemplos de fatos sociais por serem",
  ["escolhas individuais, criadas livremente por cada aluno.",
   "exteriores ao indivíduo e exercerem coerção sobre ele.",
   "ações orientadas apenas por sentimentos e emoções.",
   "resultados exclusivos da luta entre classes sociais.",
   "comportamentos biológicos herdados geneticamente."], "B",
  "Durkheim define fato social por exterioridade, coercitividade e generalidade. A luta de classes remete a Marx; a "
  "ação orientada por emoções lembra a ação afetiva de Weber.", hab="H11")
q("ciencias_humanas/sociologia/sociologia/trabalho", "medio",
  "Em uma plataforma digital, entregadores definem os próprios horários, mas recebem por tarefa, não têm férias "
  "remuneradas e podem ser desligados por uma avaliação automática.\nEssa forma de trabalho é frequentemente associada à",
  ["ampliação dos direitos trabalhistas previstos na CLT.",
   "precarização do trabalho, com transferência de riscos ao trabalhador.",
   "volta do trabalho escravo legalizado.",
   "eliminação da relação entre capital e trabalho.",
   "estabilidade garantida pelo vínculo com a plataforma."], "B",
  "A chamada uberização combina flexibilidade aparente com ausência de garantias e controle algorítmico.", hab="H22")

# ------------------------------------------------------------------ LÍNGUA PORTUGUESA
q("linguagens/lingua_portuguesa/interpretacao/inferencia", "medio",
  "A placa na porta da padaria dizia: “Não aceitamos cartão”. Embaixo, escrito à mão, alguém acrescentou: "
  "“Mas aceitamos Pix, sorrisos e boas notícias”.\nO acréscimo feito à mão produz efeito de humor porque",
  ["corrige um erro gramatical presente na placa original.",
   "mistura uma forma de pagamento real com elementos que não têm valor monetário.",
   "contradiz a placa ao informar que cartões também são aceitos.",
   "utiliza linguagem técnica própria do sistema bancário.",
   "indica que a padaria passou a cobrar preços mais altos."], "B",
  "O humor nasce da enumeração que coloca lado a lado Pix (pagamento) e sorrisos/boas notícias (sem valor monetário).", hab="H18")
q("linguagens/lingua_portuguesa/gramatica/coesao_e_coerencia", "medio",
  "“O projeto foi aprovado pela comunidade, ______ o orçamento ainda precise ser revisto pela prefeitura.”\n"
  "O conectivo que preenche a lacuna mantendo o sentido de concessão e a correção gramatical é",
  ["porque", "portanto", "embora", "logo", "assim que"], "C",
  "A relação é de concessão (aprovado apesar da revisão pendente) e o verbo está no subjuntivo (“precise”), "
  "o que exige “embora”. “Porque” e “assim que” indicam causa e tempo; “portanto” e “logo”, conclusão.", hab="H21")

# ------------------------------------------------------------------ LITERATURA
q("linguagens/literatura/literatura/escolas_literarias", "medio",
  "Em “Iracema” (1865), José de Alencar narra o encontro entre uma indígena tabajara e um colonizador português, "
  "do qual nasce Moacir, considerado o primeiro cearense.\nEssa narrativa expressa um projeto do Romantismo brasileiro que consistia em",
  ["denunciar com objetividade científica a violência da colonização.",
   "construir um mito de origem nacional, idealizando a figura indígena.",
   "romper com a linguagem poética por meio do verso livre.",
   "valorizar o cotidiano urbano e a crítica à burguesia carioca.",
   "imitar fielmente os modelos clássicos da Antiguidade greco-romana."], "B",
  "O indianismo romântico idealizou o indígena como herói e símbolo da nacionalidade. Objetividade científica é "
  "Naturalismo; verso livre, Modernismo; crítica à burguesia urbana, Realismo; imitação dos clássicos, Arcadismo.", hab="H16")
q("linguagens/literatura/literatura/analise_de_obras", "medio",
  "Em “Memórias Póstumas de Brás Cubas” (1881), de Machado de Assis, o narrador conta sua vida depois de morto e "
  "dedica o livro “ao verme que primeiro roeu as frias carnes” de seu cadáver.\nEsse recurso narrativo contribui para",
  ["garantir a imparcialidade total do relato.",
   "criar um tom irônico, que expõe a vaidade e o egoísmo do narrador e de sua classe.",
   "aproximar o romance da poesia épica, com exaltação do herói.",
   "reforçar a idealização amorosa típica do Romantismo.",
   "eliminar a presença do narrador, que se torna apenas observador."], "B",
  "O defunto autor, livre de convenções, ironiza a si mesmo e a elite do Segundo Reinado; a obra inaugura o Realismo no Brasil.", hab="H16")

# ------------------------------------------------------------------ LÍNGUAS ESTRANGEIRAS
q("linguagens/lingua_estrangeira/ingles/compreensao_textual", "facil",
  "Library notice: “Starting next month, books can be renewed online up to three times. Overdue books will no longer "
  "be charged a fee, but users with overdue items cannot borrow new ones until they are returned.”\n"
  "De acordo com o aviso, a partir do próximo mês,",
  ["os livros atrasados passarão a gerar multa diária.",
   "o usuário poderá renovar o empréstimo pela internet até três vezes.",
   "a renovação de livros só poderá ser feita presencialmente.",
   "quem estiver com livro atrasado poderá pegar novos livros.",
   "a biblioteca deixará de emprestar livros."], "B",
  "“can be renewed online up to three times” = renovação online até três vezes; o aviso elimina a multa, mas bloqueia novos empréstimos.", hab="H5")
q("linguagens/lingua_estrangeira/espanhol/compreensao_textual", "facil",
  "Cartel en una estación de metro: “Ceda el asiento a personas mayores, embarazadas y personas con discapacidad. "
  "Un pequeño gesto hace un viaje más amable para todos.”\nO cartaz tem como objetivo principal",
  ["proibir o uso de assentos por passageiros jovens.",
   "incentivar atitudes de gentileza em relação a grupos com prioridade.",
   "informar o horário de funcionamento do metrô.",
   "anunciar a venda de bilhetes com desconto.",
   "pedir que os passageiros evitem viajar em pé."], "B",
  "“Ceda el asiento” = ceda o assento; o texto convida à gentileza com grupos prioritários.", hab="H6")


def conferir() -> None:
    """Refaz os cálculos das questões numéricas."""
    assert round((5 + 1.8 * 8) * 1.25, 2) == 24.25
    assert 9 * 9 * 8 * 7 == 4536
    assert (72 / 3.6) ** 2 / (2 * 40) == 5.0
    assert round(5.5 * (20 / 60) * 30 * 0.8, 2) == 44.0
    assert 23 * 88 / 46 == 44.0
    assert round(2.0 * 0.2 / 1.0, 2) == 0.4
    assert 1 / 4 * 1 / 2 == 0.125


def gerar_jsonl(destino: Path) -> int:
    conferir()
    destino.parent.mkdir(parents=True, exist_ok=True)
    # distribui as letras corretas (no rascunho todas são B/C/D; o embaralhamento evita padrão de gabarito)
    import random
    rnd = random.Random(2026)
    with open(destino, "w", encoding="utf-8") as f:
        for i, p in enumerate(P, 1):
            alts = list(p["alts"])
            correta = alts["ABCDE".index(p["gab"])]
            if not any(ch.isdigit() for ch in correta):  # numéricas ficam em ordem crescente (padrão ENEM)
                rnd.shuffle(alts)
            gab = "ABCDE"[alts.index(correta)]
            area, disc, ass, sub = p["caminho"].split("/")
            h = hashlib.sha256((p["enunciado"] + "|".join(alts)).encode()).hexdigest()
            qq = Questao(
                id=f"FFF-AUT-{h[:10]}", banca="AUTORAL", instituicao="Far From Federal", ano=2026, prova="Piloto autoral",
                numero=i, enunciado=p["enunciado"], texto_apoio=p["apoio"],
                alternativas=[Alternativa(letra=l, texto=t) for l, t in zip("ABCDE", alts)], gabarito=gab,
                pagina_origem=1, fonte_pdf="autoral:claude-opus-5-5:piloto", hash_documento=h,
                metodo_extracao="autoral", confianca_extracao=1.0, alertas=["aguarda_revisao_humana"],
                classificacao=Classificacao(area=area, disciplina=disc, assunto=ass, subassunto=sub,
                                            habilidades=[f"ENEM:{p['hab']}"] if p["hab"] else [],
                                            dificuldade=Dificuldade(p["dif"]), confianca=0.9, modelo="autoral"),
                status_validacao=StatusValidacao.REVISAO_HUMANA,
            )
            linha = json.loads(qq.model_dump_json())
            linha["resolucao"] = p["resolucao"]
            f.write(json.dumps(linha, ensure_ascii=False) + "\n")
    return len(P)


if __name__ == "__main__":
    print(gerar_jsonl(Path("data/autorais/piloto.jsonl")))
