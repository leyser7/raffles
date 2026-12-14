from abc import ABC, abstractmethod

from src.domain.entities.ticket import Ticket


class TicketRepository(ABC):
    @abstractmethod
    def list_taken(self) -> list[Ticket]:
        """Boletas reservadas o pagadas."""

    @abstractmethod
    def reserve(self, ticket: Ticket) -> bool:
        """Guarda la boleta solo si está libre. False si ya no lo está."""

    @abstractmethod
    def save(self, ticket: Ticket) -> None: ...

    @abstractmethod
    def release(self, ticket_id: str) -> None: ...
