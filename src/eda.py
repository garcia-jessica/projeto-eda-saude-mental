from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


plt.rcParams["figure.dpi"] = 100
plt.rcParams["savefig.dpi"] = 130
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
plt.rcParams["axes.titlesize"] = 12
plt.rcParams["axes.labelsize"] = 10
plt.rcParams["font.size"] = 10


def save_plot(fig, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def treatment_rate_by_family_history(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("historico_familiar")
        .agg(proporcao_tratamento=("tratamento", lambda x: np.mean(x == "Sim")), registros=("tratamento", "size"))
        .reset_index()
    )


def treatment_rate_by_remote_work(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("trabalho_remoto")
        .agg(proporcao_tratamento=("tratamento", lambda x: np.mean(x == "Sim")), registros=("tratamento", "size"))
        .reset_index()
    )


def work_interference_distribution(df: pd.DataFrame) -> pd.DataFrame:
    order = ["Nunca", "Raramente", "As vezes", "Frequentemente", "Sem condicao"]
    counts = df["interfere_trabalho"].value_counts().reindex(order).fillna(0)
    result = counts.reset_index()
    result.columns = ["interfere_trabalho", "registros"]
    result["proporcao"] = result["registros"] / result["registros"].sum()
    return result


def treatment_by_age_gender(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["faixa_etaria", "genero"])
        .agg(proporcao_tratamento=("tratamento", lambda x: np.mean(x == "Sim")), registros=("tratamento", "size"))
        .reset_index()
    )


def plot_age_distribution(df: pd.DataFrame, figures_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(df["idade"], bins=20, color="#4c72b0", edgecolor="white")
    ax.set_title("Distribuicao da idade dos respondentes")
    ax.set_xlabel("Idade")
    ax.set_ylabel("Frequencia")
    fig.tight_layout()
    return save_plot(fig, figures_dir / "01_distribuicao_idade.png")


def plot_gender_distribution(df: pd.DataFrame, figures_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4))
    counts = df["genero"].value_counts()
    ax.bar(counts.index, counts.values, color="#55a868")
    ax.set_title("Distribuicao por genero")
    ax.set_xlabel("Genero")
    ax.set_ylabel("Quantidade")
    for index, value in enumerate(counts.values):
        ax.text(index, value, str(value), ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    return save_plot(fig, figures_dir / "02_distribuicao_genero.png")


def plot_grouped_treatment(df: pd.DataFrame, column: str, title: str, xlabel: str, path: Path) -> Path:
    table = pd.crosstab(df[column], df["tratamento"], normalize="index") * 100
    table = table.reindex(columns=["Sim", "Nao"]).fillna(0).round(1)

    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(table.index))
    width = 0.35
    ax.bar(x - width / 2, table["Sim"], width, label="Sim", color="#c44e52")
    ax.bar(x + width / 2, table["Nao"], width, label="Nao", color="#8c8c8c")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("% dos respondentes")
    ax.set_ylim(0, 100)
    ax.set_xticks(x, table.index)
    ax.legend(title="Buscou tratamento", fontsize=8)
    for xpos, value in zip(x - width / 2, table["Sim"]):
        ax.text(xpos, value + 1, f"{value:.0f}%", ha="center", fontsize=8)
    for xpos, value in zip(x + width / 2, table["Nao"]):
        ax.text(xpos, value + 1, f"{value:.0f}%", ha="center", fontsize=8)
    fig.tight_layout()
    return save_plot(fig, path)


def plot_work_interference(df: pd.DataFrame, figures_dir: Path) -> Path:
    result = work_interference_distribution(df)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(result["interfere_trabalho"], result["registros"], color="#4c72b0")
    ax.set_title("Frequencia com que a saude mental interfere no trabalho")
    ax.set_xlabel("Frequencia relatada")
    ax.set_ylabel("Quantidade de respondentes")
    ax.tick_params(axis="x", rotation=15)
    for index, value in enumerate(result["registros"]):
        ax.text(index, value, str(int(value)), ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    return save_plot(fig, figures_dir / "05_interferencia_trabalho.png")


def plot_treatment_by_age_gender(df: pd.DataFrame, figures_dir: Path) -> Path:
    result = treatment_by_age_gender(df)
    pivot = result.pivot(index="faixa_etaria", columns="genero", values="proporcao_tratamento").fillna(0)
    pivot = pivot * 100
    ax = pivot.plot(kind="bar", figsize=(7, 4), color=["#c44e52", "#4c72b0", "#8172b2", "#55a868"])
    ax.set_title("% que buscou tratamento por faixa etaria e genero")
    ax.set_xlabel("Faixa etaria")
    ax.set_ylabel("% que buscou tratamento")
    ax.set_ylim(0, 100)
    ax.legend(title="Genero", fontsize=7)
    fig = ax.get_figure()
    fig.tight_layout()
    return save_plot(fig, figures_dir / "06_tratamento_por_faixa_genero.png")


def run_eda(df: pd.DataFrame, reports_dir: Path, figures_dir: Path) -> dict:
    """Executa analises simples e salva tabelas e graficos."""
    analyses = {
        "historico": treatment_rate_by_family_history(df),
        "remoto": treatment_rate_by_remote_work(df),
        "interferencia": work_interference_distribution(df),
        "idade_genero": treatment_by_age_gender(df),
    }

    figures = [
        plot_age_distribution(df, figures_dir),
        plot_gender_distribution(df, figures_dir),
        plot_grouped_treatment(
            df,
            "historico_familiar",
            "Busca por tratamento conforme historico familiar",
            "Possui historico familiar de transtornos mentais",
            figures_dir / "03_tratamento_por_historico.png",
        ),
        plot_grouped_treatment(
            df,
            "trabalho_remoto",
            "Busca por tratamento conforme regime de trabalho",
            "Trabalha remotamente ao menos 50% do tempo",
            figures_dir / "04_tratamento_por_remoto.png",
        ),
        plot_work_interference(df, figures_dir),
        plot_treatment_by_age_gender(df, figures_dir),
    ]
    analyses["figures"] = figures

    for name in ["historico", "remoto", "interferencia", "idade_genero"]:
        analyses[name].to_csv(reports_dir / f"analise_{name}.csv", index=False, encoding="utf-8")
    return analyses
