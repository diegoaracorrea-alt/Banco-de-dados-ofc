# banco-questoes — v0.5

Pipeline de coleta, extração, estruturação, gabarito, classificação e auditoria de questões de vestibulares.

## Situação do banco (04/12/2026) — 90.346 questões, 86.210 validadas

| Origem | Questões | Validadas | Observação |
|---|---|---|---|
| ENEM 2009–2025 (Inep) | 5.633 | 3.189 | 1.232 sem gabarito oficial publicado |
| FUVEST 1ª fase 2005–2026 | 1.518 | 1.108 | |
| **PAS/UnB 2016–2026 (Cebraspe)** — novo | 2.529 | 1.911 | Certo/Errado, numérico (tipo B) e A–D (tipo C) |
| **ITA 2008–2026 (objetivas)** — novo | 1.380 | 716 | fórmulas e figuras vão para revisão |
| Autorais — múltipla escolha (modelos) | 39.161 | 39.161 | |
| **Autorais — Certo/Errado (modelos)** — novo | 40.125 | 40.125 | 50% C / 50% E |
| **Total** | **90.346** | **86.210** | |

Oficiais: 11.060 questões de 4 bancas. Autorais: 79.286, todas marcadas `banca=AUTORAL` e
`alertas=gerada_por_modelo_parametrizado` para nunca se misturarem com questões de prova.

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
python src/bq/carga_certo_errado.py                   # itens Certo/Errado autorais
python benchmark/comparar_referencia.py <ref.jsonl> 2024 "<prova>,<gabarito>,1" "<prova>,<gabarito>,2"
pytest -q                                             # 15 testes (BQ_TEST_DSN para incluir o PostgreSQL)
```
Banco pronto: `gunzip -c bq_dump.sql.gz | psql -d bq`.
