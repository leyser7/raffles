from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

TICKET_IDS = tuple(f"{number:02d}" for number in range(100))

Name = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=2, max_length=60),
]


class TicketState(StrEnum):
    AVAILABLE = "available"
    RESERVED = "reserved"
    PAID = "paid"


class Ticket(BaseModel):
    id: str
    state: TicketState = TicketState.AVAILABLE
    name: str = ""


class Reservation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Name


class TicketUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    state: TicketState
    name: Name | None = None
