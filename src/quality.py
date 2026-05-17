from pathlib import Path

import pandas as pd


def save_quality_report(diagnostics: dict, output_path: Path) -> Path:
    """Salva um resumo simples de qualidade dos dados."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        file.write("Resumo de qualidade dos dados\n")
        file.write("============================\n\n")
        file.write("Antes do tratamento\n")
        file.write(f"Shape: {diagnostics['antes']['shape']}\n")
        file.write(f"Duplicatas: {diagnostics['antes']['duplicatas']}\n")
        file.write(f"Nulos: {diagnostics['antes']['nulos']}\n\n")
        file.write("Depois do tratamento\n")
        file.write(f"Shape: {diagnostics['depois']['shape']}\n")
        file.write(f"Duplicatas: {diagnostics['depois']['duplicatas']}\n")
        file.write(f"Nulos: {diagnostics['depois']['nulos']}\n")
    return output_path


def validate_processed_data(df: pd.DataFrame) -> list[str]:
    """Retorna uma lista de problemas simples encontrados no dataset tratado."""
    problems = []
    if df.empty:
        problems.append("Dataset tratado vazio.")
    if df.duplicated().sum() > 0:
        problems.append("Dataset tratado possui duplicatas.")
    if not df["idade"].between(18, 75).all():
        problems.append("Existem idades fora da faixa esperada.")
    required_columns = {"idade", "genero", "faixa_etaria", "historico_familiar", "tratamento"}
    missing = required_columns.difference(df.columns)
    if missing:
        problems.append(f"Colunas obrigatorias ausentes: {sorted(missing)}")
    return problems
