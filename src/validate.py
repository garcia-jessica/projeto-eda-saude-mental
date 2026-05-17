from pathlib import Path
from zipfile import ZipFile

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_DIR = PROJECT_ROOT.parent
PROCESSED_CSV = PROJECT_ROOT / "data" / "processed" / "saude_mental_tratado.csv"
REPORT_PDF = PROJECT_ROOT / "reports" / "relatorio.pdf"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
ZIP_PATH = DOCUMENTS_DIR / "projeto_eda_saude_mental.zip"
NOTEBOOK = PROJECT_ROOT / "eda_saude_mental.ipynb"
TEXT_FILES_TO_CHECK = [
    PROJECT_ROOT / "README.md",
    PROJECT_ROOT / "requirements.txt",
    NOTEBOOK,
    PROCESSED_CSV,
    PROJECT_ROOT / "reports" / "qualidade_dados.txt",
]
TEXT_FILES_TO_CHECK.extend((PROJECT_ROOT / "src").glob("*.py"))
BAD_CHARACTER_CODES = {
    0xFEFF: "BOM",
    0x200B: "zero width space",
    0x200C: "zero width non-joiner",
    0x200D: "zero width joiner",
    0x2022: "bullet especial",
    0x2014: "travessao especial",
    0x2013: "hifen especial",
    0x201C: "aspas inteligentes",
    0x201D: "aspas inteligentes",
    0x2018: "aspas inteligentes",
    0x2019: "aspas inteligentes",
    0x2502: "box drawing",
    0x251C: "box drawing",
    0x2514: "box drawing",
    0x2500: "box drawing",
}


def check(condition: bool, message: str) -> None:
    status = "PASSOU" if condition else "FALHOU"
    print(f"[{status}] {message}")
    if not condition:
        raise AssertionError(message)


def check_utf8_and_simple_characters() -> None:
    for path in TEXT_FILES_TO_CHECK:
        raw = path.read_bytes()
        check(not raw.startswith(b"\xef\xbb\xbf"), f"{path.name} esta em UTF-8 sem BOM")
        text = raw.decode("utf-8")
        found = [label for code, label in BAD_CHARACTER_CODES.items() if chr(code) in text]
        check(not found, f"{path.name} nao contem caracteres Unicode decorativos")


def main() -> None:
    check(PROCESSED_CSV.exists(), "CSV tratado foi gerado")
    df = pd.read_csv(PROCESSED_CSV)
    check(df.shape[0] > 0 and df.shape[1] > 5, "CSV tratado possui linhas e colunas suficientes")
    check(int(df.duplicated().sum()) == 0, "CSV tratado nao possui duplicatas")
    check({"idade", "genero", "faixa_etaria", "tratamento"}.issubset(df.columns), "colunas principais estao em portugues")
    check(NOTEBOOK.exists() and NOTEBOOK.stat().st_size > 0, "notebook simples foi gerado")
    check("comentarios" not in df.columns, "coluna de comentarios livres foi removida do CSV tratado")
    for column in ["historico_familiar", "tratamento", "trabalho_remoto"]:
        check(not df[column].isin(["Yes", "No"]).any(), f"valores de {column} foram traduzidos para portugues")

    figures = list(FIGURES_DIR.glob("*.png"))
    check(len(figures) >= 4, "graficos foram gerados")
    check(all(path.stat().st_size > 0 for path in figures), "graficos nao estao vazios")
    check(REPORT_PDF.exists() and REPORT_PDF.stat().st_size > 0, "PDF foi gerado")
    check_utf8_and_simple_characters()

    check(ZIP_PATH.exists() and ZIP_PATH.stat().st_size > 0, "ZIP final foi criado em Documents")
    with ZipFile(ZIP_PATH) as zip_file:
        check(zip_file.testzip() is None, "ZIP final esta integro")
        names = zip_file.namelist()
        check(any(name.endswith("saude_mental_tratado.csv") for name in names), "ZIP contem CSV tratado")
        check(any(name.endswith("relatorio.pdf") for name in names), "ZIP contem relatorio PDF")
        check(any(name.endswith("eda_saude_mental.ipynb") for name in names), "ZIP contem notebook")

    print("Validacoes concluidas com sucesso.")


if __name__ == "__main__":
    main()
