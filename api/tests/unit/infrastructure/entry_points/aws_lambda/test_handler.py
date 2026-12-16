import json

import pytest

from src.application import containers
from src.domain.entities.ticket import Ticket, TicketState
from src.infrastructure.entry_points.aws_lambda.handler import handler


@pytest.fixture(autouse=True)
def repository(ticket_repository, monkeypatch):
    monkeypatch.setattr(
        containers,
        "ticket_repository",
        lambda: ticket_repository,
    )
    return ticket_repository


def call(route, ticket_id=None, body=None):
    event = {"routeKey": route}
    if ticket_id is not None:
        event["pathParameters"] = {"id": ticket_id}
    if body is not None:
        event["body"] = json.dumps(body)
    response = handler(event, None)
    return response["statusCode"], json.loads(response["body"])


def update(ticket_id, body):
    return call("PUT /api/admin/tickets/{id}", ticket_id, body)


def test_public_list_has_100_tickets_with_names(repository):
    repository.save(Ticket(id="07", state=TicketState.RESERVED, name="Ana"))
    status, body = call("GET /api/tickets")
    assert status == 200
    assert len(body) == 100
    assert body[7] == {"id": "07", "state": "reserved", "name": "Ana"}
    assert body[8] == {"id": "08", "state": "available", "name": ""}


def test_the_public_cannot_reserve(repository):
    status, _ = call(
        "POST /api/tickets/{id}/reservation",
        "01",
        {"name": "Ana"},
    )
    assert status == 404
    assert repository.items == {}


@pytest.mark.parametrize("ticket_id", ["100", "1", "abc"])
def test_unknown_ticket(ticket_id):
    assert update(ticket_id, {"state": "paid", "name": "Ana"})[0] == 404


@pytest.mark.parametrize(
    "body",
    [{}, {"state": "lost"}, {"state": "paid", "name": "x" * 61}],
)
def test_update_rejects_invalid_body(body, repository):
    assert update("01", body)[0] == 400
    assert repository.items == {}


def test_admin_reserves_marks_paid_sees_names_and_releases(repository):
    assert update("05", {"state": "reserved", "name": "Ana"})[0] == 200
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
