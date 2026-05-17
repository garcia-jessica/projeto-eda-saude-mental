from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages


def write_section(fig, y_start: float, title: str, paragraphs: list[str], fontsize: int = 9, width: int = 92) -> float:
    """Escreve uma secao em uma figura e retorna a nova posicao vertical."""
    fig.text(0.08, y_start, title, fontsize=11, weight="bold")
    y = y_start - 0.022
    for paragraph in paragraphs:
        lines = []
        current = ""
        for word in paragraph.split():
            if len(current) + len(word) + 1 <= width:
                current = (current + " " + word).strip()
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        for line in lines:
            fig.text(0.08, y, line, fontsize=fontsize)
            y -= 0.018
        y -= 0.010
    return y - 0.005


def calculate_statistics(df: pd.DataFrame) -> dict:
    return {
        "total_registros": len(df),
        "total_colunas": df.shape[1],
        "idade_media": round(float(df["idade"].mean()), 1),
        "idade_mediana": int(df["idade"].median()),
        "idade_min": int(df["idade"].min()),
        "idade_max": int(df["idade"].max()),
        "perc_buscou_tratamento": round((df["tratamento"] == "Sim").mean() * 100, 1),
        "perc_historico_familiar": round((df["historico_familiar"] == "Sim").mean() * 100, 1),
        "perc_trabalho_remoto": round((df["trabalho_remoto"] == "Sim").mean() * 100, 1),
    }


def add_first_page(pdf: PdfPages, df: pd.DataFrame, diagnostics: dict) -> None:
    stats = calculate_statistics(df)
    date_today = pd.Timestamp.today().strftime("%d/%m/%Y")
    fig = plt.figure(figsize=(8.27, 11.69))

    fig.text(0.5, 0.955, "Analise Exploratoria de Dados", ha="center", fontsize=16, weight="bold")
    fig.text(0.5, 0.925, "Saude Mental no Setor de Tecnologia", ha="center", fontsize=12)
    fig.text(
        0.5,
        0.900,
        "Pos-Graduacao em Engenharia de Dados  |  Python para engenharia de dados",
        ha="center",
        fontsize=9,
        style="italic",
    )
    fig.text(0.5, 0.880, f"Data: {date_today}", ha="center", fontsize=8.5)
    fig.add_artist(plt.Line2D([0.08, 0.92], [0.865, 0.865], color="#888888", linewidth=0.6))

    y = 0.84
    y = write_section(
        fig,
        y,
        "1. Introducao",
        [
            "Este trabalho apresenta uma analise exploratoria do dataset Mental Health in Tech Survey (OSMI, 2014), que reune respostas de profissionais da area de tecnologia sobre saude mental no ambiente de trabalho. O objetivo e descrever o perfil dos respondentes, identificar padroes na busca por tratamento e discutir relacoes com historico familiar, regime de trabalho, faixa etaria e genero.",
        ],
    )
    y = write_section(
        fig,
        y,
        "2. Fonte dos dados",
        [
            "Dataset publico da OSMI (Open Sourcing Mental Illness), republicado no Kaggle em https://www.kaggle.com/datasets/osmi/mental-health-in-tech-survey. Arquivo original com colunas como Timestamp, Age, Gender, Country, family_history, treatment, work_interfere e remote_work.",
        ],
    )
    y = write_section(
        fig,
        y,
        "3. ETL",
        [
            "Os passos aplicados foram: padronizacao dos nomes das colunas para snake_case; tratamento do campo de genero, reduzindo variacoes textuais a quatro categorias; conversao da idade para numerico e descarte de registros fora da faixa 18 a 75 anos; criacao da variavel derivada faixa_etaria; descarte das colunas comments e state; traducao de Yes/No para Sim/Nao nas colunas principais e renomeacao para portugues.",
        ],
    )
    y = write_section(
        fig,
        y,
        "4. Qualidade dos dados",
        [
            f"Apos o ETL restaram {stats['total_registros']} registros e {stats['total_colunas']} colunas, sem duplicatas no arquivo tratado. Idade: media de {stats['idade_media']} anos (mediana {stats['idade_mediana']}, faixa de {stats['idade_min']} a {stats['idade_max']}). {stats['perc_buscou_tratamento']}% dos respondentes buscaram tratamento, {stats['perc_historico_familiar']}% possuem historico familiar de transtornos mentais e {stats['perc_trabalho_remoto']}% trabalham em regime remoto.",
            f"No diagnostico inicial foram encontradas {diagnostics['antes']['duplicatas']} duplicatas.",
        ],
    )
    write_section(
        fig,
        y,
        "5. Perguntas de analise",
        [
            "(1) Pessoas com historico familiar buscam mais tratamento? (2) O trabalho remoto influencia a busca por tratamento? (3) A saude mental interfere no trabalho? (4) Existe diferenca entre faixas etarias e generos?",
        ],
    )
    pdf.savefig(fig)
    plt.close(fig)


def add_figures_page(pdf: PdfPages, figures_dir: Path) -> None:
    fig, axes = plt.subplots(3, 2, figsize=(8.27, 11.69))
    fig.suptitle("6. Analises e visualizacoes", fontsize=12, weight="bold", y=0.97, x=0.08, ha="left")

    charts = [
        "01_distribuicao_idade.png",
        "02_distribuicao_genero.png",
        "03_tratamento_por_historico.png",
        "04_tratamento_por_remoto.png",
        "05_interferencia_trabalho.png",
        "06_tratamento_por_faixa_genero.png",
    ]
    captions = [
        "Fig. 1 - Distribuicao da idade.",
        "Fig. 2 - Distribuicao por genero.",
        "Fig. 3 - Tratamento x historico familiar.",
        "Fig. 4 - Tratamento x trabalho remoto.",
        "Fig. 5 - Interferencia no trabalho.",
        "Fig. 6 - Tratamento x faixa etaria e genero.",
    ]

    for axis, chart, caption in zip(axes.flat, charts, captions):
        path = figures_dir / chart
        if path.exists():
            axis.imshow(plt.imread(path))
        axis.axis("off")
        axis.set_title(caption, fontsize=8.5, loc="left", pad=4)

    fig.subplots_adjust(top=0.94, bottom=0.03, left=0.04, right=0.96, hspace=0.32, wspace=0.10)
    pdf.savefig(fig)
    plt.close(fig)


def add_conclusion_page(pdf: PdfPages) -> None:
    fig = plt.figure(figsize=(8.27, 11.69))
    y = 0.93
    y = write_section(
        fig,
        y,
        "7. Conclusao",
        [
            "A analise indica que o historico familiar e o fator mais fortemente associado a busca por tratamento de saude mental. Pessoas com historico familiar buscaram tratamento em proporcao maior do que aquelas sem historico. Esse padrao sugere tanto um componente familiar quanto maior abertura para reconhecer sintomas.",
            "Ja o regime de trabalho, remoto ou presencial, apresenta efeito modesto sobre a busca por tratamento. Outros fatores parecem mais relevantes nessa decisao.",
            "A interferencia da saude mental no trabalho e comum entre quem tem alguma condicao: a maior parte dos respondentes relata interferencia ao menos as vezes, reforcando a importancia de politicas corporativas voltadas ao tema.",
            "Diferencas por faixa etaria e genero tambem aparecem. Mulheres e pessoas nao binarias tendem a buscar tratamento em proporcao maior do que homens em algumas faixas etarias, padrao que deve ser interpretado com cuidado por causa do tamanho dos grupos.",
        ],
    )
    write_section(
        fig,
        y,
        "8. Limitacoes",
        [
            "O dataset e de 2014 e tem vies conhecido: amostra voluntaria, respondentes majoritariamente dos EUA e dependencia de auto-relato. Algumas perguntas tem muitos nulos. Por isso, as conclusoes devem ser lidas como indicativas, nao generalizaveis para todo o setor de tecnologia. A analise tambem e puramente descritiva, sem inferencia ou modelagem preditiva.",
        ],
    )
    fig.text(
        0.5,
        0.04,
        "Relatorio gerado automaticamente pelo projeto Python de EDA",
        ha="center",
        fontsize=8,
        style="italic",
        color="#666666",
    )
    pdf.savefig(fig)
    plt.close(fig)


def generate_report(report_path: Path, df, diagnostics: dict, analyses: dict) -> Path:
    """Gera relatorio em 3 paginas no padrao do modelo de referencia."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    figures_dir = Path(analyses["figures"][0]).parent
    with PdfPages(report_path) as pdf:
        add_first_page(pdf, df, diagnostics)
        add_figures_page(pdf, figures_dir)
        add_conclusion_page(pdf)
    return report_path
