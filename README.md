# banco-questoes — v0.7

Pipeline de coleta, extração, estruturação, gabarito, classificação e auditoria de questões de vestibulares.

## Situação do banco (05/12/2026): 100.812 questões, 89.290 validadas

| Origem | Questões | Validadas | Observação |
|---|---|---|---|
| ENEM 1998–2025 (Inep) | 6.191 | 3.189 | 1998–2008 e 1.232 de PPL sem gabarito oficial publicado |
| **UECE 2010–2026 (CEV)**: novo | 8.478 | 2.020 | ~6.000 só com gabarito preliminar: ficam fora da validação |
| PAS/UnB 2016–2026 (Cebraspe) | 2.529 | 1.911 | |
| FUVEST 1ª fase 2005–2026 | 1.518 | 1.108 | |
| ITA 2008–2026 | 1.380 | 716 | |
| **UEM 2020–2026 (somatória)**: novo | 1.141 | 823 | |
| **UFPR 2022–2027**: novo | 289 | 237 | |
| Autorais (modelos) | 79.286 | 79.286 | separadas como `banca=AUTORAL` |

Questões oficiais: **21.526** (eram 11.060 na v0.5).

### Resoluções e classificação das autorais (v0.7)
- **79.286 questões autorais com resolução comentada** (`questao.resolucao`, origem `regra:modelo_gerador`):
  `src/bq/gerar/resolucoes.py` tem um resolvedor por modelo (todos os 115). Ele relê os dados do enunciado,
  refaz a conta passo a passo e, quando o erro é identificável, explica o engano de cada distrator
  ("somou as porcentagens", "esqueceu de converter W para kW"...). Associações e fatos: confere par a par e diz,
  para cada alternativa errada, qual é o par correto.
  **Garantia:** o resolvedor só devolve texto se a resposta recalculada for exatamente a alternativa do gabarito
  (teste `tests/test_resolucoes.py`); nos 79.286 casos houve 100% de concordância.
- Itens Certo/Errado: a questão-base de cada item é reconstruída (mesma semente 2027 da geração) e a resolução
  termina com "Item CERTO/ERRADO" e, no errado, onde está o erro.
- **Classificação ampliada** (`classificacao` + `classificacao_habilidade`): competência e habilidade da Matriz de
  Referência do ENEM (47 habilidades cadastradas em `habilidade`), tipo de raciocínio (cálculo, conceito,
  memorização, interpretação, modelagem) e pré-requisitos, por regra fixa por modelo (`gerar/classificacao_autoral.py`,
  confiança 0,8). As 10.312 oficiais com disciplina conhecida também ganharam registro de classificação.
- Oficiais (21,5 mil) ainda **sem** resolução: exigem modelo de IA via API (estimativa: US$ 10–25 com Haiku 5.5 em
  lote, incluindo conferência contra o gabarito oficial). Aguardando autorização/chave.

### Extrator genérico (v0.6)
`src/bq/extract/generico.py` atende provas com "01." / "01 -" / "Questão 01" e alternativas "A)" ou somatória
("01)…16)"). A numeração só é aceita em sequência, o que evita confundir com linhas de poema, tabelas e itens "1. 2. 3."
dentro de enunciados. Também testa cada "1" como possível início para pular a capa e as instruções, aceita alternativas
dispostas em grade (A D / B E / C) e reconhece blocos de língua estrangeira com a mesma numeração.
Gabaritos: `gabarito_blocos.py` (UECE: seções por disciplina e versão), triplas questão/soma/alternativas (UEM),
marcador ► na própria prova (UFPR). Descoberta: `collector/rastreador.py` segue só links de vestibular dentro do
host oficial e respeita o robots.txt; downloads ficam em `data/downloads_<BANCA>.json`.

### Método Certo/Errado
- **PAS/UnB (oficial):** `src/bq/extract/pas.py` lê itens "NN enunciado" com recuo deslocado e o texto de apoio
  anterior a "julgue os itens". O gabarito definitivo (linhas Item/Gabarito) define o tipo de cada item:
  C/E → `certo_errado`, número → `resposta_numerica`, A–D → `multipla_escolha` (4 alternativas), X → anulado,
  TipoD → discursivo (ignorado). Cadernos 2016–2017 usam dígitos em fonte deslocada (`==` = 11) e são decodificados;
  quando o número só pode ser inferido pela ordem, o item recebe `numero_inferido_pela_ordem` e vai para revisão se a
  contagem não fechar com o gabarito.
  A Parte 1 (línguas estrangeiras) **não** foi usada: o gabarito traz conjuntos 1–10 sem dizer de qual língua é cada um.
- **Autorais:** cada instância nova do gerador (semente 2027) vira um item "A resposta correta é: …", com a
  alternativa certa (gabarito C) ou um distrator do próprio modelo (gabarito E), sorteado meio a meio.

### Qualidade medida (não estimada)
1. **Benchmark independente — ENEM 2024 vs. dataset github.com/piresramon/gpt-4-enem (MIT):**
   - gabarito igual à referência em **121 de 121** pares não ambíguos (os 4 "erros" do relatório bruto vêm de um único
     pareamento ambíguo com alternativas-imagem);
   - figura detectada em 97,7% das questões que têm figura;
   - alternativas idênticas à referência em 85,6% dos pares; similaridade média das alternativas 0,994;
   - cobertura do pareamento 81% — limitada pela própria referência, que transcreve fórmulas por extenso
     ("fração, numerador…", "3,0 metros"), impossibilitando o pareamento automático de parte de Matemática/Natureza.
2. **Auditoria de consistência** (600 questões validadas sorteadas por banca, conferidas contra a camada de texto do PDF):
   - ENEM: **589/600 (98,2%)** sem alternativa trocada, cortada ou contaminada;
   - FUVEST: **553/600 (92,2%)** — os erros restantes são quadros "Note e adote" ao lado das alternativas e
     frações empilhadas. **Recomendação: revisão humana por amostragem da FUVEST antes de publicar.**

### Limitações conhecidas
- Fórmulas: frações empilhadas e radicais viram texto linear; essas questões são marcadas (`formula_reconstruir`,
  `fonte_matematica`, `possivel_fracao_ou_formula_linearizada`) e ficam pendentes para a rota multimodal (não implementada:
  exige chave de API e autorização de gasto).
- Fontes sem mapa Unicode (PPL antigos, FUVEST 2010/2012) → `texto_codificacao_quebrada` (precisa de OCR).
- FUVEST 2006 (PDF sem marcação de negrito), 2018 (gabarito em imagem), 2019/2021/2022 (prova não localizada) ficaram de fora.
- PAS: Parte 1 (línguas) não extraída; 2016–2017 com parte dos números inferidos pela ordem (ficam em revisão).
- ITA: PDFs em LaTeX; acentos recompostos (`corrigir_acentos`), mas radicais/frações quebrados → revisão. ITA 2026,
  Português e Química 2018 não extraídos (layout diferente).
- Não coletados: UFMG (erro 502/certificado), UFRGS (conexão recusada), Vunesp (403), UERJ e Unicamp (robots.txt proíbe).
  PDFs "soltos" em sites de terceiros não foram usados: costumam ser cópias sem autorização e não dão rastreabilidade.
- Unicamp: robots.txt proíbe todo o site (`Disallow: /`) → coleta automática não é permitida.
- Classificação pedagógica por IA não rodou (sem chave de API). A área do ENEM já sai pela regra do número da questão.
- **Direitos:** material coletado para uso interno. Publicar exige autorização/parecer (ver tabela `fonte`).

## Rodar
```bash
pip install -e ".[dev]"
docker compose up -d                                  # postgres + redis + minio
export BQ_CA_BUNDLE=$(python -m certifi)              # e acrescente config/certs/*.pem (intermediário do Inep)
python -m bq.cli descobrir --fonte inep_enem --anos 2009 2010 ... 2025
python -c "import sqlite3,json; from bq.collector.selecao_enem import selecionar,aplicar; db=sqlite3.connect('data/estado.sqlite3'); e=selecionar(db); aplicar(db,e); json.dump(e,open('data/selecao_enem.json','w'))"
python -m bq.cli baixar
python -m bq.lote_enem                                # gera data/jsonl/*.jsonl + data/resumo_lote_enem.json
python -m bq.lote_fuvest
psql -d bq -f sql/003_resposta_numerica.sql            # tipo B do PAS
python src/bq/lote_pas.py && python src/bq/carga_pas.py   # PAS/UnB (usa data/pas/selecao.json)
python src/bq/lote_ita.py && python src/bq/carga_ita.py   # ITA (usa data/selecao_ita.json)
python src/bq/carga_certo_errado.py
psql -d bq -f sql/004_resolucao_habilidades.sql
python src/bq/gerar/resolver_autorais.py && python src/bq/db/carga_classificacao.py data/autorais/*.jsonl data/jsonl/*.jsonl
python -m bq.collector.rastreador uece www.cev.uece.br https://www.cev.uece.br/category/vestibular/
python src/bq/fontes_uece.py && python -m bq.collector.baixar_lista UECE urls.txt && python src/bq/lote_uece.py
python src/bq/lote_uem.py && python src/bq/lote_ufpr.py && python src/bq/carga_lotes.py uece uem ufpr                   # itens Certo/Errado autorais
python benchmark/comparar_referencia.py <ref.jsonl> 2024 "<prova>,<gabarito>,1" "<prova>,<gabarito>,2"
pytest -q                                             # 21 testes (BQ_TEST_DSN para incluir o PostgreSQL)
```
Banco pronto: `gunzip -c bq_dump.sql.gz | psql -d bq`.
