
import typer
from typing import List, Optional
from src.pipeline.airfreight_db_pipeline import airfreight_db_pipeline

air=typer.Typer()


@air.command()
def update(
    is_export: bool = typer.Option(True, "--export", "-e", help="Export airfreight data"),
    is_import: bool = typer.Option(True, "--import", "-i", help="Import airfreight data"),
):
    airfreight_db_pipeline(is_export=is_export,is_import=is_import)
    

