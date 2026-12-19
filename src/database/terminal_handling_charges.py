from typing import List, Literal
from src.models.db.terminal_handling_charges import TerminalHandlingCharge
from src.utils.connection import mongo_blok_db, mongo_test_db
from src.config.logger import logger


def _get_collection(mode: Literal["TEST", "BLOK"] = "TEST"):
    db = mongo_test_db() if mode == "TEST" else mongo_blok_db()
    return db["terminal_handling_charges"]


def get_test_terminal_handling_charges_by_port_country(port_country: str)->List[TerminalHandlingCharge]:
    collection = _get_collection(mode="TEST")
    results = collection.find({"port_country": port_country})
    if not results:
        return None
    terminal_handling_list=[]

    try:
        for result in results:
            terminal_handling_list.append(TerminalHandlingCharge(**result))
    except Exception as e:
        print(f"Validation error for port country {port_country}: {e}")
        return None
    return terminal_handling_list

