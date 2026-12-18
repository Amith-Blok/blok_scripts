from typing import Dict, List, Literal
from src.models.db.terminal_handling import TerminalHandling
from src.utils.connection import mongo_blok_db, mongo_test_db
from src.config.logger import logger
import pymongo


def _get_collection(mode: Literal["TEST", "BLOK"] = "TEST"):
    db = mongo_test_db() if mode == "TEST" else mongo_blok_db()
    return db["terminal_handling_charges"]


def get_test_terminal_handling_charges_by_port_code(port_code: str):
    collection = _get_collection(mode="TEST")
    result = collection.find_one({"port_code": port_code})
    if not result:
        return None

    try:
        return TerminalHandling(**result)
    except Exception as e:
        print(f"Validation error for port {port_code}: {e}")
        return None
