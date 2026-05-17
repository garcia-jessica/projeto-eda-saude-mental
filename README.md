# Projeto EDA - Saude Mental no Setor de Tecnologia

## Objetivo

Este projeto faz uma analise exploratoria simples do dataset **Mental Health in Tech Survey**, com foco em tratamento de dados, qualidade, analises com pandas/numpy e graficos com matplotlib.

Pos-graduacao: Engenharia de Dados.

Disciplina: Python para Engenharia de Dados.

O trabalho nao usa modelo preditivo, machine learning, dashboard web, Streamlit, Power BI, seaborn ou scikit-learn.

## Fonte dos dados

- Dataset: Mental Health in Tech Survey
- Fonte: Kaggle / OSMI
- Link: https://www.kaggle.com/datasets/osmi/mental-health-in-tech-survey

O script tenta baixar automaticamente uma copia publica do arquivo `survey.csv`. Se o download nao funcionar, baixe o CSV pelo Kaggle e coloque manualmente em:

```text
data/raw/
```

## Estrutura

```text
projeto_eda_saude_mental/
|-- data/
|   |-- raw/
|   `-- processed/
|-- reports/
|   |-- figures/
|   `-- relatorio.pdf
|-- src/
|   |-- ingestion.py
|   |-- etl.py
|   |-- quality.py
|   |-- eda.py
|   |-- report.py
|   |-- validate.py
|   `-- main.py
|-- README.md
|-- eda_saude_mental.ipynb
|-- requirements.txt
```

## Dependencias

Requer Python 3.10+.

```powershell
pip install -r requirements.txt
```

## Como executar

Entre na pasta do projeto:

```powershell
cd "$env:USERPROFILE\Documents\projeto_eda_saude_mental"
```

Rode o projeto:

```powershell
python -m src.main
```

Valide os arquivos:

```powershell
python -m src.validate
```

## Arquivos gerados

- `data/raw/survey.csv`: dados brutos
- `data/processed/saude_mental_tratado.csv`: dados tratados em portugues
- `reports/figures/*.png`: graficos
- `reports/qualidade_dados.txt`: resumo de qualidade
- `reports/relatorio.pdf`: relatorio final
- `eda_saude_mental.ipynb`: notebook simples de apoio
- `..\projeto_eda_saude_mental.zip`: ZIP final salvo em Documents

## Tratamentos realizados

- Padronizacao dos nomes das colunas
- Renomeacao das principais colunas para portugues
- Remocao de espacos extras
- Tratamento simples de nulos
- Remocao de duplicatas
- Padronizacao de genero
- Remocao de idades impossiveis
- Criacao de faixa etaria
- Traducao dos principais valores para portugues

## Perguntas analisadas

1. Pessoas com historico familiar buscam mais tratamento?
2. Trabalho remoto influencia busca por tratamento?
3. Saude mental interfere no trabalho?
4. Existe diferenca por faixa etaria e genero?

## Observacao

O projeto foi mantido simples, semelhante a uma atividade de aula: dados em memoria, funcoes separadas, pandas/numpy/matplotlib e relatorio curto.
