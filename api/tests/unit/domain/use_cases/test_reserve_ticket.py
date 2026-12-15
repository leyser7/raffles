from src.domain.entities.ticket import Ticket, TicketState
from src.domain.use_cases.reserve_ticket import ReserveTicket


def test_reserves_a_free_ticket(ticket_repository):
    ticket = ReserveTicket(ticket_repository).execute("01", "Ana")
    expected = Ticket(id="01", state=TicketState.RESERVED, name="Ana")
    assert ticket == expected
    assert ticket_repository.items["01"] == expected


def test_returns_none_when_the_ticket_is_taken(ticket_repository):
    ReserveTicket(ticket_repository).execute("01", "Ana")
    assert ReserveTicket(ticket_repository).execute("01", "Luis") is None
    assert ticket_repository.items["01"].name == "Ana"
