import pytest

from src.domain.entities.ticket import Ticket, TicketState, TicketUpdate
from src.domain.use_cases.update_ticket import NameRequiredError, UpdateTicket
from tests.fakes import FakeTicketRepository


def test_marks_a_ticket_as_paid():
    repository = FakeTicketRepository()
    update = TicketUpdate(state=TicketState.PAID, name="Ana")
    ticket = UpdateTicket(repository).execute("05", update)
    assert ticket == Ticket(id="05", state=TicketState.PAID, name="Ana")
    assert repository.items["05"] == ticket


def test_available_releases_the_ticket():
    repository = FakeTicketRepository()
    repository.save(Ticket(id="05", state=TicketState.PAID, name="Ana"))
    update = TicketUpdate(state=TicketState.AVAILABLE)
    ticket = UpdateTicket(repository).execute("05", update)
    assert ticket == Ticket(id="05")
    assert repository.items == {}


def test_a_taken_ticket_needs_a_name():
    update = TicketUpdate(state=TicketState.PAID)
    with pytest.raises(NameRequiredError):
        UpdateTicket(FakeTicketRepository()).execute("05", update)
