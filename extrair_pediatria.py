import argparse
import configparser
import math
import re
import unicodedata
from pathlib import Path

import pandas as pd

TARGET_SHEETS = {
    "Pediatras-DIARISMO": {
        "output_name": "Diarismo",
    },
    "Pediatras - UTIN A": {
        "output_name": "Utin A",
    },
    "Pediatras- UTIN B": {
        "output_name": "Utin B",
    },
    "Sala de Parto": {
        "output_name": "Sala de Parto",
    },
}

DEFAULT_CONFIG = {
    "date_format": "iso",
    "output_dir": "output",
}

CONFIG_SECTION = "settings"


def normalize_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and math.isnan(value):
        return ""

    text = str(value).strip()
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = text.upper().replace("\n", " ")
    text = re.sub(r"\s+", " ", text)
    return text


def clean_name(value) -> str:
    text = str(value).strip()
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s*-\s*\d+\s*$", "", text).strip()
    return text


def is_effective_blank(value) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    return str(value).strip() == ""


def find_header_and_columns(df: pd.DataFrame, sheet_name: str):
    header_row = None
    for row_idx in range(min(len(df), 25)):
        values = [normalize_text(v) for v in df.iloc[row_idx].tolist()]
        has_date = any(v == "DATA" or v.startswith("DATA ") for v in values)
        has_value = any("COMPLEM" in v for v in values) if sheet_name == "Sala de Parto" else any("LIQUID" in v for v in values)

        if has_date and has_value:
            header_row = row_idx
            break

    if header_row is None:
        raise ValueError(f"Não foi possível localizar o cabeçalho da aba: {sheet_name}")

    values = [normalize_text(v) for v in df.iloc[header_row].tolist()]

    name_col = None
    date_col = None
    value_col = None

    for col_idx, value in enumerate(values):
        if "MEDIC" in value or "PROFISSIONAL" in value:
            name_col = col_idx
        if value.startswith("DATA"):
            date_col = col_idx
        if sheet_name == "Sala de Parto":
            if "COMPLEM" in value:
                value_col = col_idx
        else:
            if "LIQUID" in value:
                value_col = col_idx

    if name_col is None or date_col is None or value_col is None:
        raise ValueError(
            f"Não foi possível localizar todas as colunas na aba {sheet_name}. "
            f"name_col={name_col}, date_col={date_col}, value_col={value_col}"
        )

    return header_row, name_col, date_col, value_col


def build_name_overrides(df: pd.DataFrame, header_row: int, name_col: int, date_col: int, value_col: int) -> dict[int, str]:
    overrides: dict[int, str] = {}
    row_idx = header_row + 1

    while row_idx < len(df):
        raw_name = df.iat[row_idx, name_col]
        normalized_name = normalize_text(raw_name)

        if not normalized_name or "TOTAL" in normalized_name:
            row_idx += 1
            continue

        current_group = [row_idx]
        current_parts = [clean_name(raw_name)]
        next_idx = row_idx + 1

        while next_idx < len(df):
            next_raw_name = df.iat[next_idx, name_col]
            next_normalized_name = normalize_text(next_raw_name)
            if not next_normalized_name or "TOTAL" in next_normalized_name:
                break

            current_date = pd.to_datetime(df.iat[current_group[-1], date_col], errors="coerce")
            next_date = pd.to_datetime(df.iat[next_idx, date_col], errors="coerce")
            current_value = pd.to_numeric(df.iat[current_group[-1], value_col], errors="coerce")
            next_value = pd.to_numeric(df.iat[next_idx, value_col], errors="coerce")

            same_event_pattern = (
                pd.notna(current_date)
                and pd.notna(next_date)
                and current_date == next_date
                and pd.notna(current_value)
                and pd.notna(next_value)
                and float(current_value) == float(next_value)
            )

            continuation_pattern = (
                is_effective_blank(df.iat[next_idx, date_col])
                and is_effective_blank(df.iat[next_idx, value_col])
            )

            if not same_event_pattern and not continuation_pattern:
                break

            current_group.append(next_idx)
            current_parts.append(clean_name(next_raw_name))
            next_idx += 1

        full_name = clean_name(" ".join(part for part in current_parts if part))
        if len(current_group) > 1 and full_name:
            for idx in current_group:
                overrides[idx] = full_name

        row_idx = next_idx

    return overrides


def format_event_date(value, date_format: str) -> str:
    date_value = pd.to_datetime(value, errors="coerce")
    if pd.isna(date_value):
        return ""

    if date_format == "br":
        return date_value.strftime("%d/%m/%Y")
    return date_value.date().isoformat()



def extract_sheet(df: pd.DataFrame, sheet_name: str, date_format: str = "iso") -> list[dict]:
    header_row, name_col, date_col, value_col = find_header_and_columns(df, sheet_name)
    name_overrides = build_name_overrides(df, header_row, name_col, date_col, value_col)

    current_name = None
    records = []

    for row_idx in range(header_row + 1, len(df)):
        name_value = df.iat[row_idx, name_col]
        date_value = df.iat[row_idx, date_col]
        value_value = df.iat[row_idx, value_col]

        normalized_name = normalize_text(name_value)

        if normalized_name:
            if "TOTAL" in normalized_name:
                current_name = None
                continue
            current_name = name_overrides.get(row_idx, clean_name(name_value))

        event_date = pd.to_datetime(date_value, errors="coerce")
        amount = pd.to_numeric(value_value, errors="coerce")

        if pd.notna(event_date) and current_name and pd.notna(amount) and float(amount) > 0:
            records.append(
                {
                    "Nome do Profissional": current_name,
                    "Pasta de Trabalho": TARGET_SHEETS[sheet_name]["output_name"],
                    "Data do Evento": format_event_date(event_date, date_format),
                    "Valor Liquido": round(float(amount), 2),
                }
            )

    return records



def consolidate_workbook(input_file: str | Path, date_format: str = "iso") -> pd.DataFrame:
    all_records = []

    for sheet_name in TARGET_SHEETS:
        df = pd.read_excel(input_file, sheet_name=sheet_name, header=None)
        records = extract_sheet(df, sheet_name, date_format=date_format)
        all_records.extend(records)

    result = pd.DataFrame(all_records)
    if not result.empty:
        result = result.sort_values(
            by=["Nome do Profissional", "Pasta de Trabalho", "Data do Evento"],
            ascending=[True, True, True],
        ).reset_index(drop=True)

    return result



def get_config_path(base_dir: str | Path | None = None) -> Path:
    root = Path(base_dir) if base_dir else Path(__file__).resolve().parent
    return root / "extrair_pediatria.conf"



def load_config(base_dir: str | Path | None = None) -> dict[str, str]:
    config_path = get_config_path(base_dir)
    parser = configparser.ConfigParser()
    settings = DEFAULT_CONFIG.copy()

    if config_path.exists():
        parser.read(config_path, encoding="utf-8")
        if parser.has_section(CONFIG_SECTION):
            section = parser[CONFIG_SECTION]
            settings["date_format"] = section.get("date_format", settings["date_format"]).strip().lower()
            settings["output_dir"] = section.get("output_dir", settings["output_dir"]).strip() or settings["output_dir"]
    else:
        save_config(settings, base_dir=base_dir)

    if settings["date_format"] not in {"iso", "br"}:
        settings["date_format"] = DEFAULT_CONFIG["date_format"]

    return settings



def save_config(settings: dict[str, str], base_dir: str | Path | None = None) -> Path:
    config_path = get_config_path(base_dir)
    parser = configparser.ConfigParser()
    parser[CONFIG_SECTION] = {
        "date_format": settings.get("date_format", DEFAULT_CONFIG["date_format"]),
        "output_dir": settings.get("output_dir", DEFAULT_CONFIG["output_dir"]),
    }
    with config_path.open("w", encoding="utf-8") as fp:
        parser.write(fp)
    return config_path



def resolve_output_dir(output_dir: str | Path, base_dir: str | Path | None = None) -> Path:
    output_path = Path(output_dir)
    if not output_path.is_absolute():
        root = Path(base_dir) if base_dir else Path(__file__).resolve().parent
        output_path = root / output_path
    output_path.mkdir(parents=True, exist_ok=True)
    return output_path



def generate_outputs(input_file: str | Path, output_dir: str | Path, date_format: str = "iso", prefix: str | None = None) -> tuple[Path, Path, int]:
    input_path = Path(input_file)
    result = consolidate_workbook(input_path, date_format=date_format)

    if result.empty:
        raise ValueError("Nenhum registro válido foi encontrado.")

    output_path = resolve_output_dir(output_dir)
    file_prefix = prefix or f"{input_path.stem}_consolidado"
    csv_path = output_path / f"{file_prefix}.csv"
    xlsx_path = output_path / f"{file_prefix}.xlsx"

    result.to_csv(csv_path, index=False, encoding="utf-8-sig")
    result.to_excel(xlsx_path, index=False)

    return csv_path, xlsx_path, len(result)



def main():
    config = load_config()

    parser = argparse.ArgumentParser(
        description="Extrai Nome do Profissional, Pasta de Trabalho, Data do Evento e Valor Liquido das abas de interesse."
    )
    parser.add_argument("arquivo_entrada", help="Caminho do arquivo .xls ou .xlsx de origem")
    parser.add_argument(
        "--date-format",
        choices=["iso", "br"],
        default=config["date_format"],
        help="Formato da data na saída: iso (AAAA-MM-DD) ou br (DD/MM/AAAA)",
    )
    parser.add_argument(
        "--output-dir",
        default=config["output_dir"],
        help="Pasta onde os arquivos de saída serão gerados",
    )
    parser.add_argument(
        "--prefix",
        default=None,
        help="Prefixo dos arquivos gerados. Se omitido, usa o nome da planilha de entrada.",
    )
    parser.add_argument(
        "--save-config",
        action="store_true",
        help="Salva o formato de data e a pasta de saída no extrair_pediatria.conf",
    )

    args = parser.parse_args()

    if args.save_config:
        save_config({"date_format": args.date_format, "output_dir": args.output_dir})

    csv_path, xlsx_path, total = generate_outputs(
        input_file=args.arquivo_entrada,
        output_dir=args.output_dir,
        date_format=args.date_format,
        prefix=args.prefix,
    )

    print(f"Registros extraídos: {total}")
    print(f"CSV gerado em: {csv_path}")
    print(f"XLSX gerado em: {xlsx_path}")


if __name__ == "__main__":
    main()
