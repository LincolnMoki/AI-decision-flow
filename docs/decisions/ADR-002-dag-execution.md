
# ADR-002: Use Directed Acyclic Graphs for Workflow Execution

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

Users need to create workflows containing decision nodes
and conditional branches.

The execution engine must determine the next node while
preventing infinite execution loops.

## Decision

Represent workflows as directed acyclic graphs (DAGs).

The initial implementation will support:

- One start node.
- AI decision nodes.
- YES and NO branch connections.
- Terminal nodes.
- Graph validation before execution.

Cycles will not be supported in the initial release.

## Alternatives considered

### Unrestricted directed graphs

Allowing cycles would support more complex workflows but
would introduce additional execution requirements, including
loop limits and cycle detection during execution.

### Linear workflows

Linear execution is simpler but cannot represent meaningful
conditional branching.

### Directed acyclic graphs

DAGs support conditional branching while allowing the system
to validate the graph and execute it without cyclic traversal.

## Consequences

Positive:

- Predictable graph traversal.
- Easier validation.
- Prevention of infinite graph cycles.
- Clear execution paths.

Trade-offs:

- Users cannot create loops in the initial release.
- More complex iterative processes will require future
  architectural extensions.
