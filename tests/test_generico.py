from bq.extract.generico import normalizar, secao_de, RE_Q, RE_ALT
from bq.lote_uem import triplas, gab_de


def test_normalizar_simbolos_matematicos():
    assert normalizar("𝒑ሺ𝒙ሻൌ𝒙൅𝒂") == "p(x)=x+a"


def test_secoes_e_idiomas():
    assert secao_de("MATEMÁTICA") == ("matematica", None)
    assert secao_de("LÍNGUA ESPANHOLA") == ("lingua_estrangeira", "espanhol")
    assert secao_de("Matemática básica") is None


def test_inicio_e_alternativas():
    assert RE_Q.match("01. O título da canção").group(1) == "1"
    assert RE_Q.match("12 - Beatriz estava").group(1) == "12"
    assert RE_Q.match("3,5 metros") is None
    assert RE_ALT.match("►D) 21").group(1) == "►"


def test_gabarito_uem_somatoria():
    t = "01 \n23 \n01-02-04-16 \n02 \n05 \n01-04 \n02 \n07 \n01-02-04 \n"
    tr = triplas(t)
    assert tr[0] == (1, "23", "01-02-04-16")
    assert gab_de(tr) == {"1": "23"}  # 02 aparece com duas somas diferentes: sem gabarito
