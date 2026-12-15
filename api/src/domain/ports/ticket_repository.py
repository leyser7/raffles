from abc import ABC, abstractmethod

from src.domain.entities.ticket import Ticket


class TicketRepository(ABC):
    @abstractmethod
    def list_taken(self) -> list[Ticket]: ...

    @abstractmethod
    def save(self, ticket: Ticket) -> None: ...

    @abstractmethod
    def release(self, ticket_id: str) -> None: ...
