
# API Design — AI Decision Flow

- **Status:** Initial specification
- **Version:** 0.1.0

## 1. Purpose

This document defines the initial REST API contract for
AI Decision Flow.

The API allows users to create, validate, version and
execute AI-powered workflows.

## 2. API conventions

- Base path: `/api/v1`
- Format: JSON
- HTTP methods follow REST conventions.
- Request and response bodies use JSON.
- UUIDs identify workflows and executions.
- Timestamps use ISO 8601 in UTC.
- Validation errors use consistent structured responses.

## 3. Health endpoint

### GET /health

Checks whether the API process is responding.

Successful response:

HTTP 200

{
  "status": "healthy",
  "service": "ai-decision-flow-api"
}

## 4. Workflow endpoints

### POST /api/v1/workflows

Creates a workflow.

### GET /api/v1/workflows

Lists workflows accessible to the authenticated user.

### GET /api/v1/workflows/{workflow_id}

Retrieves a workflow and its current saved version.

### PUT /api/v1/workflows/{workflow_id}

Updates a workflow and creates a new version.

### POST /api/v1/workflows/{workflow_id}/validate

Validates workflow graph structure and configuration.

The response identifies validation errors and warnings.

## 5. Execution endpoints

### POST /api/v1/workflows/{workflow_id}/execute

Starts an asynchronous workflow execution.

The endpoint returns an execution identifier and initial status.

### GET /api/v1/executions/{execution_id}

Retrieves execution status and summary.

### GET /api/v1/executions/{execution_id}/nodes

Retrieves node-level execution results.

### GET /api/v1/executions/{execution_id}/events

Retrieves the chronological execution event history.

## 6. Execution response

Example:

{
  "execution_id": "example-uuid",
  "workflow_id": "example-workflow-uuid",
  "status": "PENDING"
}

## 7. Execution statuses

- PENDING
- RUNNING
- COMPLETED
- FAILED
- CANCELLED
- NEEDS_REVIEW

## 8. Error handling

The API will use appropriate HTTP status codes.

- 400: Invalid request or operation.
- 401: Authentication required.
- 403: Insufficient permissions.
- 404: Resource not found.
- 409: Resource or idempotency conflict.
- 422: Request validation failure.
- 429: Rate limit exceeded.
- 500: Unexpected internal error.
- 503: Required dependency unavailable.

Error responses should include a stable error code,
a human-readable message and relevant validation details.

## 9. Idempotency

Execution creation requests will support an
Idempotency-Key header.

Repeated requests using the same key within the
documented scope must not create duplicate executions.

## 10. Security

- Authenticate API requests.
- Enforce workflow ownership.
- Validate all incoming data.
- Never expose provider credentials.
- Restrict access to execution history.
- Apply request and execution limits.

## 11. Implementation status

This is an initial API specification.
Endpoint behaviour, schemas, authentication and error
contracts will be refined during implementation.
