import boto3
import pytest
from moto import mock_aws

from src.domain.entities.ticket import Ticket, TicketState
from src.infrastructure.repositories.dynamo_ticket_repo import (
    DynamoTicketRepository,
)


@pytest.fixture
def repository(monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    with mock_aws():
        table = boto3.resource("dynamodb", "us-east-1").create_table(
            TableName="tickets",
            KeySchema=[
                {"AttributeName": "pk", "KeyType": "HASH"},
                {"AttributeName": "ticket_id", "KeyType": "RANGE"},
            ],
            AttributeDefinitions=[
                {"AttributeName": "pk", "AttributeType": "S"},
                {"AttributeName": "ticket_id", "AttributeType": "S"},
            ],
            BillingMode="PAY_PER_REQUEST",
        )
        yield DynamoTicketRepository(table)


def ticket(name, state=TicketState.RESERVED):
    return Ticket(id="01", state=state, name=name)


def test_reserve_does_not_overwrite(repository):
    assert repository.reserve_if_available(ticket("Ana")) is True
    assert repository.reserve_if_available(ticket("Luis")) is False
    assert repository.list_taken() == [ticket("Ana")]


def test_save_overwrites_and_release_frees(repository):
    repository.reserve_if_available(ticket("Ana"))
    repository.save(ticket("Ana", TicketState.PAID))
    assert repository.list_taken() == [ticket("Ana", TicketState.PAID)]
    repository.release("01")
    assert repository.list_taken() == []
