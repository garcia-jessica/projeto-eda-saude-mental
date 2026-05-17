from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from src.eda import run_eda
from src.etl import clean_dataset
from src.ingestion import get_raw_dataset
from src.quality import save_quality_report, validate_processed_data
from src.report import generate_report


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
ZIP_PATH = PROJECT_ROOT.parent / "projeto_eda_saude_mental.zip"


def create_directories() -> None:
    for directory in [RAW_DIR, PROCESSED_DIR, REPORTS_DIR, FIGURES_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


def clean_previous_outputs() -> None:
    """Remove arquivos gerados em execucoes anteriores."""
    patterns = [
        PROCESSED_DIR / "saude_mental_tratado.csv",
        REPORTS_DIR / "analise_*.csv",
        REPORTS_DIR / "qualidade_dados.txt",
        REPORTS_DIR / "relatorio.pdf",
        FIGURES_DIR / "*.png",
    ]
    for pattern in patterns:
        for path in pattern.parent.glob(pattern.name):
            if path.is_file():
                path.unlink()


def create_zip() -> Path:
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with ZipFile(ZIP_PATH, "w", ZIP_DEFLATED) as zip_file:
        for path in PROJECT_ROOT.rglob("*"):
            if path.is_dir() or "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            zip_file.write(path, path.relative_to(PROJECT_ROOT.parent))
    return ZIP_PATH


def main() -> None:
    create_directories()
    clean_previous_outputs()
    raw_path = get_raw_dataset(RAW_DIR)
    df, diagnostics, processed_path = clean_dataset(raw_path, PROCESSED_DIR)
    save_quality_report(diagnostics, REPORTS_DIR / "qualidade_dados.txt")

    problems = validate_processed_data(df)
    if problems:
        raise ValueError("Problemas encontrados: " + "; ".join(problems))

    analyses = run_eda(df, REPORTS_DIR, FIGURES_DIR)
    report_path = generate_report(REPORTS_DIR / "relatorio.pdf", df, diagnostics, analyses)
    zip_path = create_zip()

    print("Projeto executado com sucesso.")
    print(f"CSV bruto: {raw_path}")
    print(f"CSV tratado: {processed_path}")
    print(f"Relatorio PDF: {report_path}")
    print(f"Graficos: {FIGURES_DIR}")
    print(f"ZIP final: {zip_path}")


if __name__ == "__main__":
    main()
