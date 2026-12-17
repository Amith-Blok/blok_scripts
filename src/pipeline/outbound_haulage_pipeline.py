from typing import Literal
from src.config.haulage import (
    HAULAGE_PORT_CORRECTION_DICT,
    INDIAN_OUTBOUND_HAULAGE_PATH,
)
from src.database.india_outbound_haulage import (
    bulk_upsert_india_outbound_haulage,
    create_index_india_outbound_haulage,
    delete_india_outbound_haulage,
)
from src.services.haulage.common import remove_duplicates, validate_and_filter_all_ports
from src.services.haulage.haulage_format import format_haulage
import pandas as pd
from src.config.logger import logger


def outbound_haulage_pipeline(
    path=INDIAN_OUTBOUND_HAULAGE_PATH,
    mode: Literal["BLOK", "TEST"] = "TEST",
    is_print: bool = False,
    is_delete: bool = False,
):
    """
    Pipeline for outbound haulage.
    """

    # ------------------------------------------------
    # Format haulage
    # ------------------------------------------------
    final_df = format_haulage(path)
    logger.info(
        f"Step 1/5 - Formatted outbound haulage data, total rows={len(final_df)}"
    )

    # ------------------------------------------------
    # Save haulage to csv
    # ------------------------------------------------
    if is_print:
        final_df.to_csv("formated_outbound_haulage.csv", index=False)
        logger.info(
            "Step 1/5 - Saved formatted outbound haulage data to CSV "
            "'formated_outbound_haulage.csv'"
        )

    # ------------------------------------------------
    # endport and startport spelling correction
    # ------------------------------------------------
    final_df["start_code"] = final_df["start_code"].replace(
        HAULAGE_PORT_CORRECTION_DICT
    )
    final_df["end_code"] = final_df["end_code"].replace(HAULAGE_PORT_CORRECTION_DICT)
    logger.info("Step 2/5 - Corrected start and end port codes")

    # ------------------------------------------------
    # Cross Check the end_code and start_code with the database
    # ------------------------------------------------
    valid_df, invalid_df = validate_and_filter_all_ports(final_df)
    if is_print:
        valid_df.to_csv("valid_outbount_haulage.csv", index=False)
        invalid_df.to_csv("invalid_outbount_haulage.csv", index=False)
        logger.info(
            "Step 3/5 - Saved validation results to CSV "
            "'valid_outbount_haulage.csv' and 'invalid_outbount_haulage.csv'"
        )
    logger.info(
        "Step 3/5 - Validated port codes against database: "
        f"valid_rows={len(valid_df)}, invalid_rows={len(invalid_df)}"
    )

    # ------------------------------------------------
    # remove the duplicate
    # ------------------------------------------------

    valid_df, duplicated_df = remove_duplicates(valid_df)
    if is_print:
        valid_df.to_csv("non_dup_outbount_haulage.csv", index=False)
        duplicated_df.to_csv("dup_outbount_haulage.csv", index=False)
        logger.info(
            "Step 4/5 - Saved non-duplicate and duplicate rows to CSV "
            "'non_dup_outbount_haulage.csv' and 'dup_outbount_haulage.csv'"
        )
    logger.info(
        "Step 4/5 - Removed duplicate rows: "
        f"kept_rows={len(valid_df)}, duplicate_rows={len(duplicated_df)}"
    )

    # ------------------------------------------------
    # Save haulage to database
    # ------------------------------------------------
    create_index_india_outbound_haulage(mode)
    logger.info(
        f"Step 5/5 - Ensured index on outbound haulage collection for mode={mode}"
    )
    valid_data = valid_df.to_dict(orient="records")
    logger.info(
        f"Step 5/5 - Preparing to upsert outbound haulage data, rows_to_upsert={len(valid_data)}"
    )
    if is_delete:
        logger.info("Step 5/5 - Deleting existing outbound haulage data from database")
        delete_india_outbound_haulage(mode=mode)
        logger.info(
            "Step 5/5 - Finished deleting existing outbound haulage data from database"
        )
    bulk_upsert_india_outbound_haulage(valid_data, mode=mode)
    logger.info(
        f"Step 5/5 - Saved outbound haulage data to database, total_rows={len(valid_data)}"
    )

    logger.info("Outbound haulage pipeline completed successfully")
