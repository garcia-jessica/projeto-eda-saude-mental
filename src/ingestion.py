from pathlib import Path

import requests


KAGGLE_URL = "https://www.kaggle.com/datasets/osmi/mental-health-in-tech-survey"
FALLBACK_CSV_URL = "https://raw.githubusercontent.com/AldataSci/Data606Project/main/survey.csv"


def find_local_csv(raw_dir: Path) -> Path | None:
    """Procura um CSV colocado manualmente em data/raw."""
    csv_files = sorted(raw_dir.glob("*.csv"))
    return csv_files[0] if csv_files else None


def download_dataset(raw_dir: Path) -> Path | None:
    """Tenta baixar uma copia publica do CSV usado no Kaggle."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    output_path = raw_dir / "survey.csv"
    try:
        response = requests.get(FALLBACK_CSV_URL, timeout=30)
        response.raise_for_status()
        if "family_history" not in response.text[:2000]:
            return None
        output_path.write_text(response.text, encoding="utf-8")
        return output_path
    except requests.RequestException:
        return None


def get_raw_dataset(raw_dir: Path) -> Path:
    """Obtem o dataset por arquivo local ou download simples."""
    local_csv = find_local_csv(raw_dir)
    if local_csv:
        return local_csv

    downloaded = download_dataset(raw_dir)
    if downloaded:
        return downloaded

    raise FileNotFoundError(
        "Nao foi possivel baixar o dataset automaticamente. "
        f"Baixe o CSV em {KAGGLE_URL} e coloque o arquivo em {raw_dir}."
    )

