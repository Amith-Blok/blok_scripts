from typing import Dict, List, Literal
from src.utils.connection import mongo_test_db, mongo_blok_db
from pymongo import ASCENDING, UpdateOne


def _get_collection(mode: Literal["BLOK", "TEST"] = "TEST"):
    db = mongo_test_db() if mode == "TEST" else mongo_blok_db()
    return db["india_outbound_haulage"]


def create_index_india_outbound_haulage(mode: Literal["BLOK", "TEST"] = "TEST"):
    collection = _get_collection(mode)
    collection.create_index(
        [
            ("start_code", ASCENDING),
            ("end_code", ASCENDING),
            ("container_type", ASCENDING),
            ("cargo_type", ASCENDING),
            ("min", ASCENDING),
            ("max", ASCENDING),
        ],
        unique=True,
    )


def delete_india_outbound_haulage(mode: Literal["BLOK", "TEST"] = "TEST"):
    collection = _get_collection(mode)
    collection.delete_many({})


def bulk_upsert_india_outbound_haulage(
    data: List[Dict], mode: Literal["BLOK", "TEST"] = "TEST"
):
    collection = _get_collection(mode)
    operations = []
    for row in data:

        operations.append(
            UpdateOne(
                {
                    "start_code": row["start_code"],
                    "end_code": row["end_code"],
                    "container_type": row["container_type"],
                    "cargo_type": row["cargo_type"],
                    "min": row["min"],
                    "max": row["max"],
                },
                {"$set": row},
                upsert=True,
            )
        )

    result = collection.bulk_write(operations)

    print("Inserted:", result.upserted_count)
    print("Updated:", result.modified_count)
