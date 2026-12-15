from src.domain.entities.ticket import Ticket, TicketState
from src.domain.use_cases.list_tickets import ListTickets


def test_lists_all_tickets_available_when_none_is_taken(ticket_repository):
    tickets = ListTickets(ticket_repository).execute()
    assert len(tickets) == 100
    assert {t.state for t in tickets} == {TicketState.AVAILABLE}


def test_taken_tickets_keep_their_position(ticket_repository):
    taken = Ticket(id="07", state=TicketState.PAID, name="Ana")
    ticket_repository.save(taken)
    tickets = ListTickets(ticket_repository).execute()
    assert tickets[7] == taken
    assert tickets[8] == Ticket(id="08")
