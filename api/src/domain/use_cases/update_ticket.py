from src.domain.entities.ticket import Ticket, TicketState, TicketUpdate
from src.domain.ports.ticket_repository import TicketRepository


class NameRequiredError(Exception):
    pass


class UpdateTicket:
    def __init__(self, repository: TicketRepository) -> None:
        self._repository = repository

    def execute(self, ticket_id: str, update: TicketUpdate) -> Ticket:
        if update.state is TicketState.AVAILABLE:
            self._repository.release(ticket_id)
            return Ticket(id=ticket_id)
        if update.name is None:
            raise NameRequiredError
        ticket = Ticket(id=ticket_id, state=update.state, name=update.name)
        self._repository.save(ticket)
        return ticket
