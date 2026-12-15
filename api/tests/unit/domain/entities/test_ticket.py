import pytest
from pydantic import ValidationError

from src.domain.entities.ticket import (
    TICKET_IDS,
    TicketState,
    TicketUpdate,
)


def test_there_are_100_ids_from_00_to_99():
    assert len(TICKET_IDS) == 100
    assert TICKET_IDS[0] == "00"
    assert TICKET_IDS[-1] == "99"


def test_update_strips_the_name():
    update = TicketUpdate(state=TicketState.RESERVED, name="  Ana ")
    assert update.name == "Ana"


@pytest.mark.parametrize("name", ["", " a ", "x" * 61])
def test_update_rejects_names_out_of_range(name):
    with pytest.raises(ValidationError):
        TicketUpdate(state=TicketState.RESERVED, name=name)


def test_update_rejects_extra_fields():
    with pytest.raises(ValidationError):
        TicketUpdate(state=TicketState.PAID, name="Ana", price=10)


def test_update_name_is_optional():
    assert TicketUpdate(state=TicketState.AVAILABLE).name is None


def test_update_rejects_unknown_state():
    with pytest.raises(ValidationError):
        TicketUpdate(state="lost")
