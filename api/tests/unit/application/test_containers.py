import pytest
from moto import mock_aws

from src.application import containers
from src.infrastructure.repositories.dynamo_ticket_repo import (
    DynamoTicketRepository,
)


@pytest.fixture(autouse=True)
def environment(monkeypatch):
    monkeypatch.setenv("TICKETS_TABLE", "tickets")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    containers.ticket_repository.cache_clear()
    yield
    containers.ticket_repository.cache_clear()


def test_builds_the_dynamo_repository():
    with mock_aws():
        assert isinstance(
            containers.ticket_repository(),
            DynamoTicketRepository,
        )


def test_reuses_the_same_repository():
    with mock_aws():
        assert containers.ticket_repository() is containers.ticket_repository()
