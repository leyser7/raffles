from src.domain.entities.ticket import Ticket, TicketState
from src.domain.use_cases.reserve_ticket import ReserveTicket
from tests.fakes import FakeTicketRepository


def test_reserves_a_free_ticket():
    repository = FakeTicketRepository()
    ticket = ReserveTicket(repository).execute("01", "Ana")
    expected = Ticket(id="01", state=TicketState.RESERVED, name="Ana")
    assert ticket == expected
    assert repository.items["01"] == expected


def test_returns_none_when_the_ticket_is_taken():
    repository = FakeTicketRepository()
    ReserveTicket(repository).execute("01", "Ana")
    assert ReserveTicket(repository).execute("01", "Luis") is None
    assert repository.items["01"].name == "Ana"
