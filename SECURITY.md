# Security

## Secrets

Do not commit secrets.

Ignored by default:

- `.env`
- `.env.*`
- `*.pem`
- `*.key`
- raw data under `data/raw/`
- processed data under `data/processed/`

Use `.env.example` for documented environment variables.

## Reporting

If you find a leaked secret or security issue, rotate the affected credential
first, then open a private issue or contact the maintainer out of band.
