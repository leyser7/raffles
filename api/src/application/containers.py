import os
from functools import cache

import boto3

from src.domain.ports.ticket_repository import TicketRepository
from src.infrastructure.repositories.dynamo_ticket_repo import (
    DynamoTicketRepository,
)


@cache
def ticket_repository() -> TicketRepository:
    table = boto3.resource("dynamodb").Table(os.environ["TICKETS_TABLE"])
    return DynamoTicketRepository(table)
