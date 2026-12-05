-- PAS/UnB tipo B: resposta numérica
ALTER TABLE questao DROP CONSTRAINT IF EXISTS questao_tipo_check;
ALTER TABLE questao ADD CONSTRAINT questao_tipo_check
  CHECK (tipo IN ('multipla_escolha','multiplas_respostas','somatoria','certo_errado','discursiva','resposta_numerica'));
