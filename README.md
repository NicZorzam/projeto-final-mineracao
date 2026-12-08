# O que os jogadores dizem sobre jogos AAA: mineração de avaliações da Steam

Projeto final de **Mineração de Dados 2026.2** (IC/UFRJ, Prof. Silas Lima Filho).
Grupo: Nicolly Zorzam Moura (DRE 121037550) e Pedro Jorge Câmara (DRE 126068409).

- **Artigo (PDF):** [`artigo/artigo.pdf`](artigo/artigo.pdf) — fonte LaTeX (modelo SBC) na mesma pasta e projeto do Overleaf compactado em [`artigo/artigo_overleaf.zip`](artigo/artigo_overleaf.zip)
- **Apresentação final (PDF):** [`apresentacoes/Sprint4_Resultados.pdf`](apresentacoes/Sprint4_Resultados.pdf)
- **Base final (Parquet, 5,8 GB):** [Google Drive](https://drive.google.com/drive/folders/1eko1pXDkzBBa40CgX2oKhJapxMtHER8U?usp=sharing)

## Perguntas de pesquisa

- **QP1:** como a recepção dos jogos AAA (recomendação, horas jogadas, idioma, ano e publicadora) difere da dos demais jogos da Steam?
- **QP2:** quais temas aparecem nas avaliações positivas e nas negativas de jogos AAA?

## Dados

- **Original:** [Steam Reviews, Games and Tags](https://www.kaggle.com/datasets/sergiodelcarpio/steam-reviews), de Sergio Del Carpio, **versão 1** (instantâneo de 30/10/2026, UTC), coletado da Steam Web API pelo pipeline [steam-recsys-e2e](https://github.com/sadelcarpio/steam-recsys-e2e). Tem 121.312.346 avaliações e 184.885 jogos (`archive.zip`, 23,3 GB). O autor publica versões novas todo mês; os números deste projeto são todos da versão 1. Pelos termos do dataset, os textos pertencem aos autores, o uso é para pesquisa e educação, e a base não deve ser usada para identificar ou contatar avaliadores.
- **Base final:** 29.573.250 avaliações de 1.527 jogos AAA, no Google Drive (link acima). Dicionário em [`base_final/DICIONARIO_DE_DADOS.md`](base_final/DICIONARIO_DE_DADOS.md).
- **Critério de AAA (C4):** jogo publicado por uma das 17 publicadoras da lista do [VideoGamesCritic](https://videogamescritic.com/findings/did-aaa-games-get-worse) (16 com jogos na Steam) ou por Koei Tecmo, Paradox ou Larian, acrescentadas pelo grupo.

Os arquivos grandes (`archive.zip`, `*.parquet`, embeddings) ficam fora do Git; veja o `.gitignore`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `codigo/` | scripts da base e da QP1 (`03` a `08`) e, em `codigo/qp2/`, o notebook do BERTopic |
| `dados_derivados/` | contagem de avaliações por jogo × idioma, comparação dos critérios de AAA, jogos selecionados, mapeamento das publicadoras e resumos da Sprint 1 |
| `base_final/` | dicionário de dados, log dos tratamentos e estatísticas descritivas (os `.parquet` ficam no Drive) |
| `resultados/qp1/` | tabelas da QP1 (AAA × demais por variável, χ² e V de Cramér) e figuras do artigo |
| `resultados/qp2/` | tabelas de tópicos do BERTopic (`topic_info_positive.csv`, `topic_info_negative.csv`) |
| `artigo/` | artigo final em PDF e fonte LaTeX (modelo SBC); arquivos da Sprint 3 |
| `apresentacoes/` | slides das quatro sprints em PDF |

## Como reproduzir

1. Instale o Python 3.12 e as dependências: `pip install -r requirements.txt`.
2. Baixe o `archive.zip` (versão 1) do Kaggle e coloque-o na **raiz** do repositório.
3. Rode, dentro de `codigo/`, os scripts em ordem:

| Script | O que faz | Saída | Tempo* |
|---|---|---|---|
| `03_reviews_por_jogo.py` | copia `games` e `game_tags` e conta as avaliações por jogo × idioma (leitura esparsa) | `dados_derivados/` | 6 min |
| `04_criterios_aaa.py` | compara os critérios de AAA e grava a lista final (C4) | `criterios_aaa.csv`, `jogos_aaa_selecionados.csv` | segundos |
| `05_base_final.py` | filtra os jogos do C4 e aplica os tratamentos | `base_final/reviews_aaa_*.parquet`, `jogos_aaa.parquet`, `log_05.json` | 6,9 min |
| `06_descrever_base.py` | estatísticas descritivas da base final | `base_final/descricao_base.json` | 2 min |
| `07_qp1_recepcao.py` | QP1: recomendação AAA × demais por variável, χ² e V de Cramér | `resultados/qp1/` | segundos |
| `08_qp1_figuras.py` | QP1: figuras 1 e 2 do artigo | `resultados/qp1/fig_*.pdf` | segundos |

\* Windows 10 64 bits, AMD Ryzen 5 2400G, 16 GB de RAM e SSD. Para rodar só a QP1, basta baixar `jogos_aaa.parquet` do Drive para `base_final/`.

4. **QP2:** o notebook [`codigo/qp2/main.ipynb`](codigo/qp2/main.ipynb) roda o BERTopic em GPU (cuML), com o ambiente de [`codigo/qp2/env.yaml`](codigo/qp2/env.yaml). Ele lê, a partir de `codigo/qp2/data/`, a lista de jogos `games_as_classes.yaml` (149 jogos em 59 franquias) e os arquivos `games.parquet` e `reviews-*.parquet` do dataset original (que você copia para essa pasta), e modela separadamente as avaliações positivas e negativas em inglês (variável `positive` no início). A execução relatada no artigo não fixou semente; as tabelas de tópicos dessa execução estão em `resultados/qp2/`.

Os scripts `01_agregar_reviews.py`, `02_consolidar_resumo.py`, `agg_users.py`, `merge_users.py` e `sparse_loader.py` são da varredura da Sprint 1, que rodou numa máquina virtual Linux, e ainda usam caminhos fixos dessa máquina; os resultados estão em `dados_derivados/sprint1_resumo_*.json`.
