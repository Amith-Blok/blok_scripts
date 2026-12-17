INDIAN_OUTBOUND_HAULAGE_PATH = "./data/haulage/in_outbound_haulage_rate_25.xlsx"
HAULAGE_HEADER_MAPPER = {
    "por code": "start_code",
    "por name": "start_name",
    "pol code": "end_code",
    "pol name": "end_name",
    "per": "container_type",
    "per": "container_name",
    "cargo type": "cargo_type",
    "cur.": "currency",
    "amount ( inr)": "rate",
    "effective date": "effective_date",
    "cargo weight min (mt)": "min",
    "cargo weight max (mt)": "max",
    "mode of transport": "transportation_mode",
}
HAULAGE_DEFAULT_HEADER = [
    "start_code",
    "start_name",
    "end_code",
    "end_name",
    "container_type",
    "container_name",
    "cargo_type",
    "currency",
    "rate",
    "effective_date",
    "min",
    "max",
    "transportation_mode",
]

HAULAGE_PORT_CORRECTION_DICT = {
    "INKTP": "INKAT",
}
