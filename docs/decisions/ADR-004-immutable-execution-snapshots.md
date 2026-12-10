
# ADR-004: Use Immutable Workflow Snapshots for Executions

- **Status:** Accepted
- **Date:** 2026-12-08

## Context

Users may edit a workflow while previous executions are
still running.

If an execution reads the latest workflow definition at
every step, an edit could unexpectedly change its behaviour.

This would make execution history difficult to reproduce
and debug.

## Decision

Every execution must reference an immutable workflow version.

When an execution starts:

1. The backend selects a saved workflow version.
2. It persists or references an immutable snapshot.
3. The execution is associated with that version.
4. Subsequent workflow edits create new versions.
5. Existing executions continue using their original snapshot.

## Alternatives considered

### Always execute the latest workflow definition

This is simpler but makes running executions vulnerable
to changes made after execution starts.

### Copy the workflow graph into every execution

This provides isolation but duplicates data for every run.

### Immutable version references

Each execution references an immutable version.
A snapshot may also be stored with the execution for
additional reproducibility guarantees.

## Consequences

Positive:

- Reproducible execution behaviour.
- Reliable historical debugging.
- Workflow edits cannot silently alter existing runs.
- Clear relationship between executions and workflow versions.

Trade-offs:

- Requires workflow version management.
- Requires a policy for retaining old versions.
- Database transactions must ensure that an execution
  references a valid saved version.
