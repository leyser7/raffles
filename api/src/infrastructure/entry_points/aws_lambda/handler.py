import json
from typing import Any

from pydantic import ValidationError

from src.application import containers
from src.domain.entities.ticket import TICKET_IDS, Reservation, TicketUpdate
from src.domain.use_cases.list_tickets import ListTickets
from src.domain.use_cases.reserve_ticket import ReserveTicket
from src.domain.use_cases.update_ticket import NameRequiredError, UpdateTicket

# Las rutas /api/admin/* las protege el autorizador JWT de API Gateway.


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    route = event["routeKey"]
    repository = containers.ticket_repository()

    if route == "GET /api/tickets":
        # Vista pública: nunca incluye nombres.
        tickets = ListTickets(repository).execute()
        return _response(
            200,
            [{"id": t.id, "state": t.state.value} for t in tickets],
        )

    if route == "GET /api/admin/tickets":
        tickets = ListTickets(repository).execute()
        return _response(200, [t.model_dump(mode="json") for t in tickets])

    ticket_id = (event.get("pathParameters") or {}).get("id")
    if ticket_id not in TICKET_IDS:
        return _response(404, {"message": "La boleta no existe"})
    body = event.get("body") or "{}"

    try:
        if route == "POST /api/tickets/{id}/reservation":
            name = Reservation.model_validate_json(body).name
            ticket = ReserveTicket(repository).execute(ticket_id, name)
            if ticket is None:
                return _response(409, {"message": "La boleta ya fue tomada"})
            return _response(201, {"id": ticket.id, "state": ticket.state})

        if route == "PUT /api/admin/tickets/{id}":
            update = TicketUpdate.model_validate_json(body)
            ticket = UpdateTicket(repository).execute(ticket_id, update)
            return _response(200, ticket.model_dump(mode="json"))
    except (ValidationError, NameRequiredError):
        return _response(400, {"message": "Datos no válidos"})

    return _response(404, {"message": "No encontrado"})


def _response(status: int, body: Any) -> dict[str, Any]:
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Cache-Control": "no-store",
        },
        "body": json.dumps(body),
    }
