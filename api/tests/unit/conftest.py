import pytest

from src.domain.entities.ticket import Ticket
from src.domain.ports.ticket_repository import TicketRepository


class FakeTicketRepository(TicketRepository):
    def __init__(self) -> None:
        self.items: dict[str, Ticket] = {}

    def list_taken(self) -> list[Ticket]:
        return list(self.items.values())

    def reserve_if_available(self, ticket: Ticket) -> bool:
        if ticket.id in self.items:
            return False
        self.save(ticket)
        return True

    def save(self, ticket: Ticket) -> None:
        self.items[ticket.id] = ticket

    def release(self, ticket_id: str) -> None:
        self.items.pop(ticket_id, None)


@pytest.fixture
def ticket_repository() -> FakeTicketRepository:
    return FakeTicketRepository()
