# Security policy

## Supported versions

Only the latest commit on `main` is supported. This is a research repo, not a library, so there are no backported fixes.

## Reporting a vulnerability

**Do not open a public issue for security problems.**

Use GitHub's private reporting: go to the **Security** tab of this repository and choose **Report a vulnerability**. Only the maintainer sees the report.

Please include:
- the file and line (or the command) involved,
- what an attacker or a careless user could do with it,
- how to reproduce it, if you can.

Reports usually get a first reply within a week.

## What counts

- Committed secrets (API keys, endpoints, `.env` contents, connection strings).
- Code that could leak or expose job-posting data.
- Unsafe handling of model output, such as executing it or building SQL from it without checks.

Typos in docs, or generic advice on secure coding, can go in a normal issue.
