from typing import Any

from src.domain.entities.ticket import Ticket
from src.domain.ports.ticket_repository import TicketRepository

_PARTITION = "RAFFLE"


class DynamoTicketRepository(TicketRepository):
    def __init__(self, table: Any) -> None:
        self._table = table

    def list_taken(self) -> list[Ticket]:
        # 100 boletas caben de sobra en una sola página de Query.
        response = self._table.query(
            KeyConditionExpression="pk = :pk",
            ExpressionAttributeValues={":pk": _PARTITION},
            ConsistentRead=True,
        )
        return [
            Ticket(id=i["ticket_id"], state=i["state"], name=i["name"])
            for i in response["Items"]
        ]

    def reserve(self, ticket: Ticket) -> bool:
        errors = self._table.meta.client.exceptions
        try:
            self._table.put_item(
                Item=self._item(ticket),
                ConditionExpression="attribute_not_exists(ticket_id)",
            )
        except errors.ConditionalCheckFailedException:
            return False
        return True

    def save(self, ticket: Ticket) -> None:
        self._table.put_item(Item=self._item(ticket))

    def release(self, ticket_id: str) -> None:
        self._table.delete_item(
            Key={"pk": _PARTITION, "ticket_id": ticket_id},
        )

    @staticmethod
    def _item(ticket: Ticket) -> dict[str, str]:
        return {
            "pk": _PARTITION,
            "ticket_id": ticket.id,
            "state": ticket.state.value,
            "name": ticket.name,
        }
