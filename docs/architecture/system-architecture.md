# AI Decision Flow — System Architecture

**Status:** Initial design  
**Project:** AI Decision Flow  
**Architecture style:** Modular monolith with durable asynchronous workflow execution

## 1. Project overview

AI Decision Flow is a visual AI workflow orchestration platform that allows users to design, validate and execute workflows containing AI-powered decision nodes.

Each decision node evaluates an input against a configured instruction and produces a strictly validated outcome:

- `YES`
- `NO`

The backend uses the outcome to determine the next node in the workflow.

The platform separates AI inference from workflow control. AI proposes decisions, while the backend validates outputs, controls execution and records results.

## 2. Problem statement

Applications increasingly use large language models to make decisions within business processes.

However, directly embedding model calls into application logic introduces several engineering challenges:

- Model responses may be inconsistent or malformed.
- A model may time out or become temporarily unavailable.
- Business processes need predictable branching behaviour.
- Failed operations need controlled retries and recovery.
- Developers need to understand why a particular decision occurred.
- Workflow changes should not unexpectedly affect executions already in progress.

AI Decision Flow addresses these challenges by providing a structured, observable and durable execution environment for AI-powered decisions.

## 3. Primary use case

### Customer support ticket routing

A support team receives incoming tickets and wants to route them automatically.

Example workflow:

1. Determine whether the ticket is urgent.
2. If urgent, determine whether it concerns payment.
3. Route payment issues to billing.
4. Route other urgent issues to priority support.
5. Route non-urgent issues to general support.

The AI evaluates the configured conditions. The backend controls branching and execution.

The system must also handle uncertain decisions, invalid model responses and service failures without silently choosing an incorrect route.

## 4. System objectives

The initial release must support:

- Visual workflow creation and editing.
- Configurable AI decision nodes.
- Directed acyclic workflow graphs.
- Workflow structural validation.
- Workflow versioning.
- Asynchronous workflow execution.
- Durable execution and retries.
- Strict decision output validation.
- Node-level execution history.
- Execution status and failure inspection.
- Idempotent execution requests.

## 5. System architecture

The application consists of the following components.

### Frontend — Next.js and React Flow

Responsibilities:

- Display the workflow canvas.
- Allow users to create and connect nodes.
- Configure decision instructions.
- Submit workflows for validation.
- Start workflow executions.
- Display execution progress and results.
- Show node-level errors and execution history.

The frontend does not determine workflow branching or make authoritative AI decisions.

### Backend API — FastAPI

Responsibilities:

- Expose REST endpoints.
- Validate incoming requests.
- Manage workflow definitions and versions.
- Persist execution records.
- Create immutable execution snapshots.
- Dispatch execution events to Inngest.
- Expose execution status and history.

The API should acknowledge execution requests without waiting for the complete workflow to finish.

### Database — PostgreSQL

Responsibilities:

- Store workflows.
- Store immutable workflow versions.
- Store execution records.
- Store node execution results.
- Store execution events.

PostgreSQL is the source of truth for application state.

### Durable orchestration — Inngest

Responsibilities:

- Coordinate workflow execution.
- Execute workflow steps.
- Manage retries.
- Handle step failures.
- Support durable execution across worker restarts.
- Coordinate asynchronous execution.

The workflow engine is responsible for coordinating execution, not deciding business outcomes.

### AI decision service — Gemini

Responsibilities:

- Receive decision instructions and relevant input.
- Evaluate the supplied context.
- Return a structured decision response.

The AI provider will be accessed through an application-level abstraction so that the implementation can support other providers later.

### Decision validator

Responsibilities:

- Validate the model response.
- Reject unexpected decision values.
- Validate required response fields.
- Handle ambiguous or incomplete outputs.
- Prevent invalid responses from controlling workflow branches.

The model must never directly control the workflow graph.

## 6. High-level execution architecture

```text
User
 |
 v
Next.js + React Flow
 |
 | HTTP request
 v
FastAPI
 |
 | Validate workflow
 | Create execution record
 | Save immutable snapshot
 | Dispatch execution event
 v
Inngest
 |
 | Execute workflow steps
 v
Workflow Execution Service
 |
 +----> Load current node
 |
 +----> AI Decision Service
 |          |
 |          v
 |        Gemini
 |          |
 |          v
 |     Decision Validator
 |
 +----> Select YES / NO branch
 |
 +----> Persist node result
 |
 +----> Continue execution
 |
 v
PostgreSQL
 |
 v
FastAPI execution endpoints
 |
 v
Frontend polling and execution visualisation
```

## 7. Workflow graph model

The initial workflow engine uses a directed acyclic graph (DAG).

A workflow consists of:

- Nodes: individual workflow operations.
- Edges: connections between nodes.
- A start node: the workflow entry point.
- Decision nodes: AI-powered conditional evaluations.
- Terminal nodes: successful workflow completion points.

Each decision node has two possible outgoing branches:

- `YES`
- `NO`

### Initial graph constraints

A valid workflow must:

1. Contain exactly one start node.
2. Contain at least one decision node.
3. Have uniquely identifiable nodes.
4. Have valid edges referencing existing nodes.
5. Have no cycles.
6. Have no unreachable nodes.
7. Have valid decision branch connections.
8. Have at least one reachable terminal node.
9. Stay within configured node and execution limits.

Cycles are deliberately excluded from the first release to simplify execution guarantees.

## 8. AI decision contract

The AI decision service returns structured data.

Conceptual response:

```json
{
  "decision": "YES",
  "reason": "The ticket explicitly reports a failed payment.",
  "confidence": 0.91
}
```

### Validation requirements

- `decision` must be exactly `YES` or `NO`.
- `reason` must be present and non-empty.
- `confidence` must be a number between 0 and 1 when supplied.
- Unexpected or malformed responses must be rejected.
- The backend must not infer a decision from free-form text.
- The backend must not silently convert an invalid response into `YES` or `NO`.

Confidence is recorded as a model-reported value. It is not treated as a calibrated probability.

Ambiguous responses may result in `NEEDS_REVIEW` rather than an automatic branch.

## 9. Workflow execution lifecycle

An execution follows this lifecycle:

```text
PENDING
   |
   v
RUNNING
   |
   +----> COMPLETED
   |
   +----> FAILED
   |
   +----> NEEDS_REVIEW
   |
   +----> CANCELLED
```

### Execution rules

1. An execution references a specific workflow version.
2. Its workflow snapshot is immutable.
3. Execution requests support idempotency keys.
4. Each node execution is recorded.
5. AI calls have explicit timeouts.
6. Retries are bounded.
7. Invalid model responses are recorded as failures or review conditions.
8. Execution progress is persisted.
9. Terminal execution states cannot be silently overwritten.
10. Execution limits prevent unbounded processing.

## 10. Workflow versioning

Workflow definitions can change over time.

Every saved workflow version receives a distinct version identifier.

When an execution starts:

1. The backend identifies the selected workflow version.
2. It creates an immutable snapshot.
3. The execution references that snapshot.
4. Later workflow edits create new versions.
5. Existing executions continue using their original snapshots.

This prevents changes to a workflow from unexpectedly changing an execution already in progress.

## 11. Initial data model

The initial database design includes:

| Entity | Responsibility |
|---|---|
| users | User accounts and ownership |
| workflows | Workflow identity and metadata |
| workflow_versions | Versioned graph definitions |
| executions | Workflow execution lifecycle |
| node_executions | Individual node results |
| execution_events | Execution history and transitions |

Relationships, indexes, constraints and transaction boundaries will be defined during database design.

## 12. API boundaries

Initial API endpoints:

### Workflow management

- `POST /api/v1/workflows`
- `GET /api/v1/workflows`
- `GET /api/v1/workflows/{workflow_id}`
- `PUT /api/v1/workflows/{workflow_id}`
- `POST /api/v1/workflows/{workflow_id}/validate`

### Execution management

- `POST /api/v1/workflows/{workflow_id}/execute`
- `GET /api/v1/executions/{execution_id}`
- `GET /api/v1/executions/{execution_id}/nodes`
- `GET /api/v1/executions/{execution_id}/events`

Execution requests return an execution identifier and initial status. The frontend initially uses polling to retrieve progress.

## 13. Reliability and security principles

The system must implement:

- Strict input validation.
- Authentication and workflow ownership checks.
- Secure secret management.
- Bounded AI request timeouts.
- Bounded retries.
- Idempotent execution requests.
- Execution concurrency limits.
- Immutable execution snapshots.
- Structured logging.
- Health checks.
- Node-level execution tracing.
- Safe handling of external service failures.

Retries must not blindly repeat non-idempotent side effects.

## 14. Initial technology stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Workflow editor | React Flow |
| Backend | Python, FastAPI |
| Validation | Pydantic |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Database driver | asyncpg |
| Orchestration | Inngest |
| AI provider | Google Gemini |
| Backend testing | Pytest |
| Frontend testing | Vitest |
| Containers | Docker |
| Local infrastructure | Docker Compose |
| CI/CD | GitHub Actions |
| Container registry | GitHub Container Registry |
| Deployment | Kubernetes |

## 15. Development strategy

The project will be developed incrementally:

1. Architecture and repository foundation.
2. Workflow graph schemas and validation.
3. Database models and workflow persistence.
4. AI decision service.
5. Durable workflow execution.
6. Visual workflow editor.
7. Execution monitoring.
8. Reliability and security.
9. Docker and CI/CD.
10. Kubernetes deployment.
11. Evaluation, documentation and portfolio demonstration.

Each stage must have automated verification before the next stage begins.

## 16. Success criteria

The initial project will be considered successful when a user can:

1. Create a workflow visually.
2. Validate its graph structure.
3. Save a versioned workflow.
4. Start an execution.
5. Have AI decision nodes evaluate configured conditions.
6. Follow the correct YES/NO branches.
7. Inspect each node's result.
8. Recover from supported transient failures.
9. Inspect failed and completed executions.
10. Deploy the application using its documented infrastructure.

The project must demonstrate not only that AI decisions work, but that the surrounding backend system handles failure, state, consistency and execution reliably.