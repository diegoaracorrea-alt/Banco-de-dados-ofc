from bq.extract.ita import corrigir_acentos
from bq.extract.pas import _num_item, classificar_resposta
from bq.models import TipoQuestao


def test_acentos_latex():
    assert corrigir_acentos("Quest˜ao") == "Questão"
    assert corrigir_acentos("´e poss´ıvel") == "é possível"
    assert corrigir_acentos("medic¸ ˜ao") == "medição"


def test_numero_codificado_pas_antigo():
    assert _num_item("== Na Idade do Bronze") == (11, "Na Idade do Bronze")
    assert _num_item("?6 texto") == (30, "texto")
    assert _num_item("20 Considere") == (20, "Considere")


def test_tipos_resposta_pas():
    assert classificar_resposta("C")[0] == TipoQuestao.CERTO_ERRADO
    assert classificar_resposta("B")[0] == TipoQuestao.MULTIPLA_ESCOLHA
    assert classificar_resposta("084")[0] == TipoQuestao.RESPOSTA_NUMERICA
    assert classificar_resposta("X")[2] is True
    assert classificar_resposta("TipoD")[0] is None
