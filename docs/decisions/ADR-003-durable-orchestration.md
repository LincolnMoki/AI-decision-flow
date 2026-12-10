
# ADR-003: Use Inngest for Durable Workflow Orchestration

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

Workflow executions may involve multiple AI requests,
database operations and external service calls.

These operations may take longer than a normal HTTP request.

The system must handle transient failures, retries and
worker interruptions without requiring the user to restart
the entire workflow manually.

## Decision

Use Inngest as the durable workflow orchestration platform.

FastAPI will:

1. Validate execution requests.
2. Create execution records.
3. Persist the workflow version snapshot.
4. Dispatch an execution event.
5. Return the execution identifier.

Inngest will coordinate workflow execution and retries.

## Alternatives considered

### Execute workflows directly inside FastAPI

This is simpler initially, but long-running requests create
problems with timeouts, worker restarts and recovery.

### Celery

Celery provides distributed task execution and a mature
background task ecosystem.

However, the project would require us to implement more of
the workflow coordination and durable execution behaviour.

### Inngest

Provides durable function execution, step coordination
and retry mechanisms.

It allows us to focus on workflow domain logic rather than
building a complete orchestration engine ourselves.

## Consequences

Positive:

- Execution is separated from HTTP request lifetimes.
- Supports durable workflow execution.
- Provides retry and step coordination mechanisms.
- Reduces the amount of orchestration infrastructure
  we need to implement ourselves.

Trade-offs:

- Introduces an external orchestration dependency.
- Requires careful coordination between Inngest state
  and PostgreSQL application state.
- Side effects must be designed to tolerate retries.
- Local development and deployment require Inngest
  integration configuration.

## Reliability requirement

Inngest retries do not automatically guarantee exactly-once
business effects.

Database writes and external side effects must use
idempotency and explicit state-transition rules.
