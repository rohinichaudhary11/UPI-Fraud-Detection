# Contributing to RupeeShield

Thank you for helping improve this educational fraud-analysis project.

## Development workflow

1. Create a branch from the current default branch.
2. Use synthetic transactions only; never commit real payment data or secrets.
3. Install the dependencies from `UPI-Fraud-Detection-main/UPI-Fraud-Detection-main/requirements.txt`.
4. Run `python manage.py check` and `python manage.py test` from the Django project directory.
5. Keep API changes documented in `docs/` and add regression tests for behavior changes.

## Pull requests

Describe the user-facing result, list validation performed, and call out any model or schema changes. Keep commits focused so they can be reviewed and reverted independently.
