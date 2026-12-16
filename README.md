# Rifa App

Rifa de 100 boletas (00 a 99). Cualquiera puede ver en `/tickets` cuáles están
libres, reservadas o pagadas y quién reservó cada una; una cinta animada
recorre las boletas libres mientras quede alguna. El tablero se adapta al
tamaño de la pantalla (en pantallas anchas caben las 100 sin desplazarse), se
actualiza solo cada 10 segundos y está pensado para proyectarse.
Solo el administrador, en `/admin`, reserva, marca pagos y libera.

| Carpeta | Qué es |
|---|---|
| `front/` | Angular 17, sitio estático en S3 + CloudFront |
| `api/` | Lambda en Python 3.12 detrás de API Gateway, bajo `/api` |
| `infra/` | CloudFormation de la aplicación (`template.yaml`) |

## Desarrollo

```bash
cd api && uv sync && uv run pytest
cd front && npm install && npm start
```

## Configuración inicial (una sola vez)

1. Tener en AWS un rol que GitHub Actions pueda asumir desde la rama `main`
   de este repositorio, con permisos para desplegar la aplicación.
2. En GitHub, Settings > Secrets and variables > Actions: secret
   `AWS_ROLE_ARN` (el ARN de ese rol) y variable `AWS_REGION`.
3. Después del primer despliegue, crear el administrador con el
   `UserPoolId` del stack, desde una terminal propia:

   ```bash
   aws cognito-idp admin-create-user --user-pool-id <id> \
     --username <correo> --message-action SUPPRESS
   aws cognito-idp admin-set-user-password --user-pool-id <id> \
     --username <correo> --password '<clave>' --permanent
   ```

## Despliegue

- `push` a `main` despliega **staging**.
- "Run workflow" sobre `main` despliega **prod**.

La URL es la salida `Url` del stack. El administrador entra por `/admin`.

## Licencia

MIT. Ver [LICENSE](LICENSE).
