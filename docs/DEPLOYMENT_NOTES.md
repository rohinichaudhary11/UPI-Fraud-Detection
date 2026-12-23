# Deployment notes

RupeeShield is configured for a small Render deployment through the repository-root `render.yaml`. Treat the service as a demonstration unless it has been reviewed for production security, monitoring, privacy, and model governance.

## Pre-deploy review

1. Confirm the build uses the nested project requirements, runs `python manage.py collectstatic --noinput`, and the start command runs migrations then launches `rupeeshield.wsgi:application`.
2. Confirm the bundled model file is present at `model/fraud_pipeline.pkl`.
3. Verify `/health` reports model readiness after deployment.
4. Exercise `/predict` with synthetic data only.
5. Configure a persistent PostgreSQL database through `DATABASE_URL` if history must survive restarts.

## After deployment

- Open the live application and submit one valid synthetic example.
- Check `/health` after a restart or redeploy.
- Review logs for model-loading or dependency errors.
- Record the deployment date and dependency versions used for the demo.

Never place API keys, credentials, private datasets, or customer transaction data in the repository or in public issue reports. Configure a unique `DJANGO_SECRET_KEY`, explicit `DJANGO_ALLOWED_HOSTS`, and HTTPS in production. Session-scoped history is not a substitute for authentication or production-grade access control.