# Raffles

Rifa de 100 boletas (00 a 99). Frontend Angular estático en S3 + CloudFront;
API en Python 3.12 sobre AWS Lambda; DynamoDB; Cognito para el administrador.
Infraestructura en `infra/template.yaml`.

## Código

- **Sin comentarios ni docstrings.** Si algo necesita explicación, se renombra
  o se extrae a una función con nombre claro. Un `TODO` tampoco entra.
- Type hints en todo el código de `api/src`.
- `api/src` es hexagonal: `domain` nunca importa de `infrastructure`; los casos
  de uso dependen solo de `ports`. Un archivo = un caso de uso.
- DynamoDB siempre por partition key, nunca `scan`.

## Tests

- `api/tests/unit/` replica la estructura de `api/src/`: cada módulo con
  lógica tiene su gemelo `test_<módulo>.py` en la misma ruta. Los puertos
  (interfaces) no llevan test.
- Los dobles de prueba y las fixtures compartidas van en `conftest.py`, en el
  nivel más alto que las necesite; los tests las reciben como argumento.
- Cobertura mínima 80 %, exigida por `make test`.

## Tooling (desde `api/`)

`uv sync`, luego `make lint`, `make test`, `make format` y `make package`.
`ruff` con línea de 79 y la regla `COM` (coma final cuando una llamada o firma
no cabe en una línea: un argumento por línea).

## Despliegue

`.github/workflows/deploy.yml`: push a `main` despliega staging y "Run
workflow" despliega prod, con OIDC hacia AWS y sin llaves permanentes. El
repo es público: no usar `pull_request_target` ni imprimir datos en los logs.
`infra/github-oidc.yaml` (el rol de AWS) no se sube; vive solo en local.
