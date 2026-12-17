from typing import List, Tuple
from dotenv.main import logger
import pandas as pd
from src.config.haulage import HAULAGE_DEFAULT_HEADER
from src.database.seaports import get_all_indian_seaport_code_as_set


def validate_and_filter_all_ports(df: pd.DataFrame):
    valid_codes = get_all_indian_seaport_code_as_set()
    logger.info(f"valid_codes:{valid_codes}")
    mask = df["start_code"].isin(valid_codes) & df["end_code"].isin(valid_codes)

    valid_df = df[mask].copy()
    invalid_df = df[~mask].copy()
    return valid_df, invalid_df


def remove_duplicates(final_df):

    # Ensure proper normalization first
    final_df["start_code"] = final_df["start_code"].str.upper().str.strip()
    final_df["end_code"] = final_df["end_code"].str.upper().str.strip()
    final_df["container_type"] = final_df["container_type"].str.upper().str.strip()
    final_df["cargo_type"] = final_df["cargo_type"].str.upper().str.strip()

    # Ensure numeric consistency
    final_df["min"] = final_df["min"].astype(float)
    final_df["max"] = final_df["max"].astype(float)

    unique_cols = [
        "start_code",
        "end_code",
        "container_type",
        "cargo_type",
        "min",
        "max",
    ]

    # Identify duplicates (keep first occurrence)
    duplicate_mask = final_df.duplicated(subset=unique_cols, keep="first")

    valid_df = final_df[~duplicate_mask].copy()
    duplicated_df = final_df[duplicate_mask].copy()

    print(f"Removed {len(duplicated_df)} duplicate rows")

    return valid_df, duplicated_df
