# Security and privacy reminders

This project is a learning-oriented fraud-screening demo. Keep the following boundaries clear when running or sharing it:

- Use synthetic transactions in examples, tests, screenshots, and issue reports.
- Keep credentials, deployment tokens, private keys, and environment files outside Git.
- Do not treat a model score as proof of fraud or as a substitute for a human-reviewed process.
- Avoid exposing the demo service to sensitive traffic without adding authentication, transport security, rate limiting, audit logging, and an appropriate data-retention policy.
- Review the training data, licensing, and privacy assumptions before reusing the model for another population.

If sensitive information is accidentally committed, remove access to the affected credential immediately and follow the repository host's secret-removal guidance. A normal follow-up commit does not make an exposed secret safe.
