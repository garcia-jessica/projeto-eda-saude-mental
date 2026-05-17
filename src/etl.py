from pathlib import Path

import numpy as np
import pandas as pd


COLUMN_TRANSLATIONS = {
    "timestamp": "data_resposta",
    "age": "idade",
    "gender": "genero",
    "country": "pais",
    "state": "estado",
    "self_employed": "autonomo",
    "family_history": "historico_familiar",
    "treatment": "tratamento",
    "work_interfere": "interfere_trabalho",
    "no_employees": "num_funcionarios",
    "remote_work": "trabalho_remoto",
    "tech_company": "empresa_tecnologia",
    "benefits": "beneficios",
    "care_options": "opcoes_cuidado",
    "wellness_program": "programa_bem_estar",
    "seek_help": "busca_ajuda",
    "anonymity": "anonimato",
    "leave": "licenca_medica",
    "mental_health_consequence": "consequencia_saude_mental",
    "phys_health_consequence": "consequencia_saude_fisica",
    "coworkers": "colegas",
    "supervisor": "supervisor",
    "mental_health_interview": "entrevista_saude_mental",
    "phys_health_interview": "entrevista_saude_fisica",
    "mental_vs_physical": "saude_mental_vs_fisica",
    "obs_consequence": "observou_consequencia",
    "comments": "comentarios",
}

YES_NO_TRANSLATION = {
    "Yes": "Sim",
    "No": "Nao",
    "Maybe": "Talvez",
    "Don't know": "Nao sei",
    "Not sure": "Nao sei",
}

WORK_INTERFERE_TRANSLATION = {
    "Never": "Nunca",
    "Rarely": "Raramente",
    "Sometimes": "As vezes",
    "Often": "Frequentemente",
    "Unknown": "Sem condicao",
    "Nao informado": "Sem condicao",
}


def to_snake_case(value: str) -> str:
    clean = value.strip().lower()
    clean = clean.replace("-", "_").replace(" ", "_")
    clean = clean.replace("?", "").replace("/", "_")
    while "__" in clean:
        clean = clean.replace("__", "_")
    return clean.strip("_")


def padronizar_genero(value: object) -> str:
    """Agrupa respostas livres de genero em poucas categorias simples."""
    if pd.isna(value):
        return "Nao informado"

    text = str(value).strip().lower()
    if not text:
        return "Nao informado"

    masculino = {"male", "m", "man", "cis male", "male-ish", "maile", "mal", "msle", "mail", "make"}
    feminino = {"female", "f", "woman", "cis female", "femake", "female ", "femail"}

    if text in masculino or "male" == text:
        return "Masculino"
    if text in feminino or "female" == text:
        return "Feminino"
    if "trans" in text or "non" in text or "queer" in text or "fluid" in text or "agender" in text:
        return "Outro/Nao binario"
    if text in {"nah", "all", "a little about you", "p"}:
        return "Nao informado"
    return "Outro/Nao binario"


def traduzir_valores(df: pd.DataFrame) -> pd.DataFrame:
    translated = df.copy()
    yes_no_columns = [
        "autonomo",
        "historico_familiar",
        "tratamento",
        "trabalho_remoto",
        "empresa_tecnologia",
        "beneficios",
        "opcoes_cuidado",
        "programa_bem_estar",
        "busca_ajuda",
        "anonimato",
        "consequencia_saude_mental",
        "consequencia_saude_fisica",
        "colegas",
        "supervisor",
        "entrevista_saude_mental",
        "entrevista_saude_fisica",
        "saude_mental_vs_fisica",
        "observou_consequencia",
    ]
    for column in yes_no_columns:
        if column in translated.columns:
            translated[column] = translated[column].replace(YES_NO_TRANSLATION)

    if "interfere_trabalho" in translated.columns:
        translated["interfere_trabalho"] = translated["interfere_trabalho"].replace(WORK_INTERFERE_TRANSLATION)
    return translated


def criar_faixa_etaria(idade: pd.Series) -> pd.Series:
    return pd.cut(
        idade,
        bins=[17, 25, 35, 45, 55, 75],
        labels=["18-25", "26-35", "36-45", "46-55", "56+"],
        include_lowest=True,
    ).astype(str)


def clean_dataset(raw_path: Path, processed_dir: Path) -> tuple[pd.DataFrame, dict, Path]:
    """Executa um ETL simples e salva o CSV tratado."""
    df = pd.read_csv(raw_path)
    diagnostics_before = {
        "shape": df.shape,
        "duplicatas": int(df.duplicated().sum()),
        "nulos": df.isna().sum().to_dict(),
    }

    df.columns = [to_snake_case(column) for column in df.columns]
    df = df.rename(columns=COLUMN_TRANSLATIONS)
    df = df.drop(columns=["comentarios", "estado"], errors="ignore")

    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].astype("string").str.strip()

    df = df.drop_duplicates()
    df["idade"] = pd.to_numeric(df["idade"], errors="coerce")
    df = df[df["idade"].between(18, 75)]
    df["idade"] = df["idade"].astype(int)

    df["genero"] = df["genero"].apply(padronizar_genero)
    df["faixa_etaria"] = criar_faixa_etaria(df["idade"])

    for column in df.select_dtypes(include=["object", "string"]).columns:
        df[column] = df[column].fillna("Nao informado")

    df = traduzir_valores(df)
    df = df.replace({"nan": "Nao informado", "<NA>": "Nao informado"})

    diagnostics_after = {
        "shape": df.shape,
        "duplicatas": int(df.duplicated().sum()),
        "nulos": df.isna().sum().to_dict(),
    }

    processed_dir.mkdir(parents=True, exist_ok=True)
    output_path = processed_dir / "saude_mental_tratado.csv"
    df.to_csv(output_path, index=False, encoding="utf-8")

    diagnostics = {"antes": diagnostics_before, "depois": diagnostics_after}
    return df, diagnostics, output_path
