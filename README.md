# Maker Challenge

Creative work and idea planning project.

## Local Development

Create a local environment file:

```sh
cp .env.template .env
```

Start the API and Postgres database:

```sh
docker compose up --build
```

The API runs on `http://localhost:8000`.

Create a local access token:

```sh
ACCESS_TOKEN=$(curl -s -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=$(grep OAUTH_USERNAME .env | cut -d= -f2-)" \
  -d "password=$(grep OAUTH_PASSWORD .env | cut -d= -f2-)" \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["access_token"])')
```

Health check:

```sh
curl http://localhost:8000/health \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

Expected response:

```json
{"status":"ok"}
```

Postgres runs on `localhost:5432` with the default development credentials in `compose.yml`.

## Mediums

The API creates a `mediums` table on startup and seeds it with `paint`, `clay`, `glass`, and `game development`.

Add mediums with:

```sh
curl -X POST http://localhost:8000/mediums \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mediums":[{"name":"woodworking"},{"name":"fiber art"}]}'
```

## OpenRouter

Set `OPENROUTER_API_KEY` before making OpenRouter calls.

```py
from app.openrouter_client import OpenRouterClient

client = OpenRouterClient()
response = client.send_message(
    "Write a short haiku about software.",
    model="moonshotai/kimi-k2.6",
)
```

OpenRouter also provides `moonshotai/kimi-latest` as an alias that redirects to the latest Kimi model.
