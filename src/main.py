import logging
from src.database.seaports import create_seaport_map
from src.database.terminal_handling import get_test_terminal_handling_charges_by_port_code
from src.integrations.google.location_client import (
    get_location_by_address,
    get_location_by_place_id,
)
from src.pipeline import air_port_db_pipeline
from src.pipeline.sea_freight_db_pipeline import sea_freight_db_pipeline
from src.pipeline.sea_rail_db_pipeline import sea_rail_db_pipeline
from src.pipeline.air_port_db_pipeline import airport_db_pipeline
from src.config.logger import logger, config_logger
from src.services.air_freight.excel_to_csv import airfreight_excel_to_csv
from src.pipeline.airfreight_db_pipeline import airfreight_db_pipeline
from src.services.exchange_rates import get_exchange_rates
from src.pipeline.destination_charges_pipeline import destination_charges_pipeline
from src.pipeline.air_port_db_pipeline import airport_db_pipeline
from src.pipeline.outbound_haulage_pipeline import outbound_haulage_pipeline


def main():
    config_logger(level=logging.INFO)
    # outbound_haulage_pipeline(mode="BLOK")
    # "NA","OC","EU","FE"
    # sea_freight_db_pipeline(is_clear_db=False, run_list=["AF"])
    th=get_test_terminal_handling_charges_by_port_code(port_code="INNSA")
    print(th)
    # get_exchange_rates()
    # sea_rail_db_pipeline(include_sheet_titles=["NEW"])
    # destination_charges_pipeline()
    # airfreight_db_pipeline(is_import=True)
    # airport_db_pipeline(include_sheet_title=["IN"])
    # create_seaport_map()
    # logger.info("Starting main")
    # response=get_location_by_address(address="Hong Kong",country="HK")
    # logger.info(f"formatted address: {response.results[0].formatted_address}")
    # logger.info(f"place_id: {response.results[0].place_id}")


if __name__ == "__main__":
    main()
