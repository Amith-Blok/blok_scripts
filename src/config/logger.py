import logging
from rich.logging import RichHandler

# Create Logger
logger = logging.getLogger("Bloksupplychain Script Logger")


def config_logger(
    file_path: str = "./logs.txt ",
    to_file=False,
    to_console=True,
    level: logger.level = logging.INFO,
):
    logger.setLevel(level=level)
    # Create file handler
    if to_file:
        file_handler = logging.FileHandler(filename=file_path)
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        )
        logger.addHandler(file_handler)

    if to_console:
        # Create console handler
        console_handler = RichHandler(
            rich_tracebacks=True,
            show_time=True,
            show_level=True,
            show_path=False,
        )
        console_handler.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
        logger.addHandler(console_handler)
