from pathlib import Path
from typing import List

from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.rule import Rule
from rich.table import Table

from src.database.line_rates import delete_blok_lines, upsert_blok_lines
from src.pipeline.freight_excel_export_pipeline import freight_excel_export_pipeline
from src.services.freight.locals_charges_adder import (
    ind_export_locals_charges_adder_by_df,
)
from src.services.sea_freight.helper import (
    clean_denormalized_data,
    flexible_denormalize_with_melt,
    format_sea_freight_df,
)


console = Console()

DEFAULT_REGIONS = [
    "EU", "NA", "OC", "ME", "FE",
    "CN", "AF", "SA", "IS", "CA",
]

DEBUG_DIR = Path("./data/debug")
TOTAL_STAGES = 4


def sea_freight_db_pipeline(
    run_list: List[str] | None = None,
    is_clear_db: bool = False,
    is_debug: bool = False,
) -> None:
    """Extract, transform, and upsert sea freight rates into the database."""

    # Use the requested regions, or fall back to the default region list.
    regions = run_list if run_list is not None else DEFAULT_REGIONS.copy()

    # Display the pipeline title and a compact run configuration.
    console.print(
        Panel(
            "[bold cyan]SEA FREIGHT PIPELINE[/bold cyan]\n"
            "[dim]Extract  ·  Transform  ·  Database Sync[/dim]",
            border_style="cyan",
            expand=False,
        )
    )

    config = Table.grid(padding=(0, 2))
    config.add_column(style="dim")
    config.add_column(style="bold")

    config.add_row("Regions", ", ".join(regions))
    config.add_row("Clear database", "[yellow]Yes[/yellow]" if is_clear_db else "No")
    config.add_row("Debug mode", "[yellow]Enabled[/yellow]" if is_debug else "Disabled")

    console.print(config)
    console.print()

    # Stage 1: Fetch the source freight data for the selected regions.
    console.print(Rule("[bold blue]1. Fetch freight data[/bold blue]"))

    with console.status(
        "[cyan]Fetching freight data from source...[/cyan]",
        spinner="dots",
    ):
        df_list = freight_excel_export_pipeline(regions)

    if not df_list:
        console.print(
            Panel(
                "[yellow]No freight data found. Nothing to process.[/yellow]",
                title="Pipeline stopped",
                border_style="yellow",
                expand=False,
            )
        )
        return

    console.print(
        f"[green]✔[/green] Retrieved [bold]{len(df_list):,}[/bold] batches"
    )

    # Optionally clear existing records before inserting the new data.
    # This is destructive, so it runs only when explicitly requested.
    if is_clear_db:
        with console.status(
            "[yellow]Clearing existing database records...[/yellow]",
            spinner="dots",
        ):
            delete_blok_lines()

        console.print("[green]✔[/green] Existing records cleared")

    # Create the debug directory only when diagnostic exports are enabled.
    if is_debug:
        DEBUG_DIR.mkdir(parents=True, exist_ok=True)

    total_rows = 0
    total_batches = len(df_list)

    # Process each source batch independently to keep progress easy to follow.
    for batch_index, df in enumerate(df_list, start=1):
        console.print()
        if total_batches!=1:
            console.print(
            Rule(
                f"[bold magenta]Batch {batch_index}/{total_batches}[/bold magenta]"
            )
        )

        # Each batch has four stages: format, denormalize, prepare, and save.
        with Progress(
            SpinnerColumn(style="cyan"),
            TextColumn("{task.description}"),
            BarColumn(bar_width=24),
            TextColumn("[bold]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task(
                "[cyan]Formatting source data",
                total=TOTAL_STAGES,
            )

            # Stage 2: Standardize the source dataframe's structure and values.
            formatted_df = format_sea_freight_df(df)

            if is_debug:
                formatted_df.to_excel(
                    DEBUG_DIR / f"batch_{batch_index}_formatted.xlsx",
                    index=False,
                )

            progress.advance(task)
            progress.update(
                task,
                description="[cyan]Denormalizing freight rates",
            )

            # Stage 3: Convert the formatted data into the structure
            # expected by downstream cleaning and database operations.
            denormalized_df = flexible_denormalize_with_melt(formatted_df)

            if is_debug:
                denormalized_df.to_excel(
                    DEBUG_DIR / f"batch_{batch_index}_denormalized.xlsx",
                    index=False,
                )

            progress.advance(task)
            progress.update(
                task,
                description="[cyan]Cleaning and preparing charges",
            )

            # Stage 4: Clean the data and add Indian export local charges
            # before preparing the final dataframe for database insertion.
            cleaned_df = clean_denormalized_data(denormalized_df)

            local_charges_df = ind_export_locals_charges_adder_by_df(
                cleaned_df
            )

            rows_to_upsert = len(local_charges_df)

            if is_debug:
                cleaned_df.to_excel(
                    DEBUG_DIR / f"batch_{batch_index}_cleaned.xlsx",
                    index=False,
                )
                cleaned_df.to_csv(
                    DEBUG_DIR / f"batch_{batch_index}_cleaned.csv",
                    index=False,
                )
                local_charges_df.to_excel(
                    DEBUG_DIR / f"batch_{batch_index}_ready_to_upsert.xlsx",
                    index=False,
                )

            progress.advance(task)
            progress.update(
                task,
                description=f"[cyan]Saving {rows_to_upsert:,} rows to database",
            )

            # Stage 5: Upsert the prepared records into the database.
            # The upsert operation inserts new records or updates matching ones.
            upsert_blok_lines(local_charges_df)
            total_rows += rows_to_upsert

            progress.advance(task)
            progress.update(
                task,
                description="[green]Batch completed",
            )

        # Print one concise result per batch after the progress bar finishes.
        console.print(
            f"[green]✔[/green] Batch {batch_index}/{total_batches} "
            f"[dim]·[/dim] [bold]{rows_to_upsert:,} rows saved[/bold]"
        )

    # Display a final summary once every batch has been processed.
    console.print()
    console.print(
        Panel(
            f"[bold green]✔ Pipeline completed successfully[/bold green]\n\n"
            f"[dim]Batches processed[/dim]       [bold]{total_batches:,}[/bold]\n"
            f"[dim]Rows submitted for upsert[/dim] [bold cyan]{total_rows:,}[/bold cyan]\n"
            f"[dim]Debug exports[/dim]            "
            f"{'Enabled' if is_debug else 'Disabled'}",
            title="Run summary",
            border_style="green",
            expand=False,
        )
    )

