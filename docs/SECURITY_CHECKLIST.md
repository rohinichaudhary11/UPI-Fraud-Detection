# Security checklist

- Set `DJANGO_SECRET_KEY` to a random secret in every deployed environment.
- Keep `DJANGO_DEBUG=false` in production.
- Restrict `DJANGO_ALLOWED_HOSTS` to deployment hostnames.
- Use HTTPS and keep proxy headers configured by the hosting platform.
- Treat uploaded CSV files as untrusted input and retain the size and row limits.
- Use synthetic data in issues, tests, screenshots, and documentation.
- Review dependency changes for compatibility with the bundled model before deployment.
