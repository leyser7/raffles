import pytest

from src.domain.entities.ticket import Ticket, TicketState, TicketUpdate
from src.domain.use_cases.update_ticket import NameRequiredError, UpdateTicket


def test_marks_a_ticket_as_paid(ticket_repository):
    update = TicketUpdate(state=TicketState.PAID, name="Ana")
    ticket = UpdateTicket(ticket_repository).execute("05", update)
    assert ticket == Ticket(id="05", state=TicketState.PAID, name="Ana")
    assert ticket_repository.items["05"] == ticket


def test_available_releases_the_ticket(ticket_repository):
    ticket_repository.save(Ticket(id="05", state=TicketState.PAID, name="Ana"))
    update = TicketUpdate(state=TicketState.AVAILABLE)
    ticket = UpdateTicket(ticket_repository).execute("05", update)
    assert ticket == Ticket(id="05")
    assert ticket_repository.items == {}


def test_a_taken_ticket_needs_a_name(ticket_repository):
    update = TicketUpdate(state=TicketState.PAID)
    with pytest.raises(NameRequiredError):
        UpdateTicket(ticket_repository).execute("05", update)
