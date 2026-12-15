from src.domain.entities.ticket import Ticket, TicketState
from src.domain.ports.ticket_repository import TicketRepository


class ReserveTicket:
    def __init__(self, repository: TicketRepository) -> None:
        self._repository = repository

    def execute(self, ticket_id: str, name: str) -> Ticket | None:
        ticket = Ticket(id=ticket_id, state=TicketState.RESERVED, name=name)
        if self._repository.reserve_if_available(ticket):
            return ticket
        return None
