# Security

Elenchos runs locally and only reads public data, but if you find a problem (for example a way to make the API
run unintended SQL, or a secret committed by mistake), please report it privately through
**GitHub → Security → Report a vulnerability** on this repository rather than opening a public issue.

Notes for anyone deploying it beyond their own machine:

- The database and dashboard ports are bound to `127.0.0.1` in `docker-compose.yml`. Keep it that way unless you put
  an authenticating proxy in front.
- Change `POSTGRES_PASSWORD` in `.env`. Never commit `.env`.
- All API inputs are validated and every query uses bound parameters.
