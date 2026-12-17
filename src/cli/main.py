import typer
from src.cli.freight import freight
from src.cli.air import air 

bk = typer.Typer()
bk.add_typer(freight,name="freight")
bk.add_typer(air,name="air")
if __name__ == "__main__":
    bk()
