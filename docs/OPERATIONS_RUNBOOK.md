# Operations runbook

## Before deployment

Run `python manage.py check`, `python manage.py test`, and `python manage.py collectstatic --noinput`. Confirm that the model file is present and required environment variables are configured.

## Health checks

`GET /health` returns status 200 only when the bundled model loads and exposes prediction behavior. A 503 response means the service should be investigated before accepting traffic.

## Safe recovery

Keep the previous deploy available for rollback. If the model or database is unavailable, stop automated traffic rather than making payment decisions from partial results. This project is educational and must not be used as a production payment control.
