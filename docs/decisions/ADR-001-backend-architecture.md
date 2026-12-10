
# ADR-001: Use FastAPI for the Backend

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

AI Decision Flow requires a backend responsible for workflow
management, graph validation, AI integration, persistence and
execution coordination.

The backend must support asynchronous operations, structured
request validation, automated testing and integration with
external services.

## Decision

Use Python and FastAPI to implement the backend API.

Use a modular architecture that separates:

- API routes
- Application services
- Domain logic
- Database access
- External integrations
- Workflow orchestration

## Alternatives considered

### Django REST Framework

Provides a mature framework with authentication, ORM and
administrative capabilities.

However, its broader framework conventions are not necessary
for the initial API-focused implementation.

### Flask

Provides flexibility but requires more manual decisions
around validation, asynchronous operations and API structure.

### FastAPI

Provides asynchronous request handling, Pydantic integration,
dependency injection and automatic OpenAPI documentation.

## Consequences

Positive:

- Strong request and response validation.
- Native asynchronous API support.
- Automatic API documentation.
- Good integration with Python AI libraries.
- Clear separation of application responsibilities.

Trade-offs:

- Authentication and other application infrastructure
  require deliberate implementation.
- We must maintain clear module boundaries as the application grows.
