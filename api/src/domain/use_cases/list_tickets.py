from src.domain.entities.ticket import TICKET_IDS, Ticket
from src.domain.ports.ticket_repository import TicketRepository


class ListTickets:
    def __init__(self, repository: TicketRepository) -> None:
        self._repository = repository

    def execute(self) -> list[Ticket]:
        taken = {t.id: t for t in self._repository.list_taken()}
        return [taken.get(i) or Ticket(id=i) for i in TICKET_IDS]
