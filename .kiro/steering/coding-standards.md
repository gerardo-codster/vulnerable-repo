---
alwaysApply: true
---

# Security-First Coding Standards

- Never hardcode secrets, API keys, passwords or tokens in source code. Use environment variables or secret managers.
- Always use parameterized queries for database operations. Never concatenate user input into SQL strings.
- Always validate and sanitize user input before processing.
- Never use `shell=True` with subprocess when handling user input.
- Never use `pickle.loads()` on untrusted data.
- Always pin dependencies to specific versions and check for known CVEs before adding new packages.
- Dockerfiles must use non-root users and specific image tags, never `latest`.
- Terraform resources must enable encryption at rest and restrict network access.
