from pydantic import BaseModel


class TerminalHandlingCharge(BaseModel):
    port_code: str
    port_name:str
    port_country:str
    currency:str
    d2:float
    d4:float
    d5:float
    h2:float
    h4:float
    s2:float
    s4:float
    r2:float
    r4:float
