from bq.gerar import templates as T
from bq.gerar.resolucoes import resolver, R


def test_todo_modelo_tem_resolvedor_e_resolucao_bate_com_gabarito():
    qs = T.produzir(40, semente=7, max_tentativas=20000)
    modelos = {g[4].__name__ for g in T.GERADORES}
    assert modelos <= set(R), modelos - set(R)
    for q in qs:
        r = resolver(q["modelo"], q["enunciado"], q["alternativas"], q["gabarito"])
        assert r, q["modelo"]
        assert f"alternativa ({q['gabarito']})" in r


def test_resolvedor_recusa_gabarito_errado():
    e = "Em um bimestre, Ana obteve as notas 6, 8 e 10. A média aritmética dessas notas é"
    alts = ["6", "7", "8", "9", "10"]
    assert resolver("m_media", e, alts, "C")
    assert resolver("m_media", e, alts, "D") is None
