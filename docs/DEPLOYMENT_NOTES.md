# Deployment notes

The project is configured for a small Render deployment through render.yaml. The service should be treated as a demonstration deployment unless it has been reviewed for production security, monitoring, privacy, and model governance.

## Pre-deploy review

1. Confirm the start command points to the Flask application in the nested project directory.
2. Confirm the model file is present at the path expected by the application.
3. Install the exact versions from requirements.txt.
4. Verify that /health reports model readiness after deployment.
5. Exercise /predict with synthetic data only.

## After deployment

- Open the live application and submit one valid synthetic example.
- Check /health after a restart or redeploy.
- Review logs for model-loading or dependency errors.
- Record the deployment date and dependency versions used for the demo.

Never place API keys, credentials, private datasets, or customer transaction data in the repository or in public issue reports.

The Flask development server reads `HOST` and `PORT` environment variables (defaulting to `127.0.0.1:5000`). Production deployments should continue to use the configured WSGI server and bind it to the platform-provided port.

The Flask development server reads `HOST` and `PORT` environment variables (defaulting to `127.0.0.1:5000`). Production deployments should continue to use the configured WSGI server and bind it to the platform-provided port.
