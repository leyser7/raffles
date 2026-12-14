import json

import pytest

from src.application import containers
from src.domain.entities.ticket import Ticket
from src.domain.ports.ticket_repository import TicketRepository
from src.infrastructure.entry_points.aws_lambda.handler import handler


class FakeRepository(TicketRepository):
    def __init__(self) -> None:
        self.items: dict[str, Ticket] = {}

    def list_taken(self) -> list[Ticket]:
        return list(self.items.values())

    def reserve(self, ticket: Ticket) -> bool:
        if ticket.id in self.items:
            return False
        self.save(ticket)
        return True

    def save(self, ticket: Ticket) -> None:
        self.items[ticket.id] = ticket

    def release(self, ticket_id: str) -> None:
        self.items.pop(ticket_id, None)


@pytest.fixture(autouse=True)
def repository(monkeypatch):
    fake = FakeRepository()
    monkeypatch.setattr(containers, "ticket_repository", lambda: fake)
    return fake


def call(route, ticket_id=None, body=None):
    event = {"routeKey": route}
    if ticket_id is not None:
        event["pathParameters"] = {"id": ticket_id}
    if body is not None:
        event["body"] = json.dumps(body)
    response = handler(event, None)
    return response["statusCode"], json.loads(response["body"])


def reserve(ticket_id, body):
    return call("POST /api/tickets/{id}/reservation", ticket_id, body)


def update(ticket_id, body):
    return call("PUT /api/admin/tickets/{id}", ticket_id, body)


def test_public_list_has_100_tickets_and_no_names():
    reserve("07", {"name": "Ana"})
    status, body = call("GET /api/tickets")
    assert status == 200
    assert len(body) == 100
    assert body[7] == {"id": "07", "state": "reserved"}
    assert all("name" not in ticket for ticket in body)


def test_a_taken_ticket_cannot_be_reserved_again(repository):
    assert reserve("01", {"name": "Ana"})[0] == 201
    assert reserve("01", {"name": "Luis"})[0] == 409
    assert repository.items["01"].name == "Ana"


@pytest.mark.parametrize(
    "body",
    [{}, {"name": "  "}, {"name": "x" * 61}, {"name": "Ana", "state": "paid"}],
)
def test_reservation_rejects_invalid_body(body, repository):
    assert reserve("01", body)[0] == 400
    assert repository.items == {}


@pytest.mark.parametrize("ticket_id", ["100", "1", "abc"])
def test_unknown_ticket(ticket_id):
    assert reserve(ticket_id, {"name": "Ana"})[0] == 404


def test_admin_sees_names_marks_paid_and_releases(repository):
    reserve("05", {"name": "Ana"})
    assert update("05", {"state": "paid", "name": "Ana"})[0] == 200
    assert call("GET /api/admin/tickets")[1][5] == {
        "id": "05",
        "state": "paid",
        "name": "Ana",
    }
    assert update("05", {"state": "available"})[0] == 200
    assert repository.items == {}


def test_admin_needs_a_name_to_take_a_ticket():
    assert update("05", {"state": "paid"})[0] == 400
