import pytest
from pydantic import ValidationError

from app.domain.workflows.models import (
    BranchType,
    NodeType,
    WorkflowDefinition,
    WorkflowEdge,
    WorkflowNode,
)
from app.domain.workflows.validator import Validation_Workflow


def create_valid_workflow() -> WorkflowDefinition:
    return WorkflowDefinition(
        name="Support Ticket Routing",
        nodes=[
            WorkflowNode(id="start", type=NodeType.START, label="Start"),
            WorkflowNode(
                id="decision-1",
                type=NodeType.DECISION,
                label="Is the ticket urgent?",
            ),
            WorkflowNode(
                id="terminal-1",
                type=NodeType.TERMINAL,
                label="Priority Support",
            ),
            WorkflowNode(
                id="terminal-2",
                type=NodeType.TERMINAL,
                label="General Support",
            ),
        ],
        edges=[
            WorkflowEdge(
                id="edge-1",
                source="start",
                target="decision-1",
            ),
            WorkflowEdge(
                id="edge-2",
                source="decision-1",
                target="terminal-1",
                branch=BranchType.YES,
            ),
            WorkflowEdge(
                id="edge-3",
                source="decision-1",
                target="terminal-2",
                branch=BranchType.NO,
            ),
        ],
    )


def get_error_codes(workflow: WorkflowDefinition) -> set[str]:
    result = Validation_Workflow(workflow)
    return {error.code for error in result.errors}


# --------------------------------------------------
# Valid workflow
# --------------------------------------------------


def test_valid_workflow():
    result = Validation_Workflow(create_valid_workflow())

    assert result.valid is True
    assert result.errors == []


# --------------------------------------------------
# Node ID validation
# --------------------------------------------------


def test_duplicate_node_id():
    workflow = create_valid_workflow()
    workflow.nodes.append(
        WorkflowNode(
            id="start",
            type=NodeType.TERMINAL,
            label="Duplicate Start",
        )
    )

    result = Validation_Workflow(workflow)

    duplicate_errors = [
        error for error in result.errors if error.code == "DUPLICATE_NODE_ID"
    ]

    assert len(duplicate_errors) == 1
    assert duplicate_errors[0].node_id == "start"


# --------------------------------------------------
# Edge ID validation
# --------------------------------------------------


def test_duplicate_edge_id():
    workflow = create_valid_workflow()
    workflow.edges.append(
        WorkflowEdge(
            id="edge-1",
            source="start",
            target="decision-1",
        )
    )

    result = Validation_Workflow(workflow)

    duplicate_errors = [
        error for error in result.errors if error.code == "DUPLICATE_EDGE_ID"
    ]

    assert len(duplicate_errors) == 1
    assert duplicate_errors[0].edge_id == "edge-1"


# --------------------------------------------------
# Start node validation
# --------------------------------------------------


def test_missing_start_node():
    workflow = create_valid_workflow()
    workflow.nodes = [node for node in workflow.nodes if node.type != NodeType.START]

    assert "INVALID_START_COUNT" in get_error_codes(workflow)


def test_multiple_start_nodes():
    workflow = create_valid_workflow()
    workflow.nodes.append(
        WorkflowNode(id="start-2", type=NodeType.START, label="Second Start")
    )

    assert "INVALID_START_COUNT" in get_error_codes(workflow)


def test_start_node_multiple_outgoing_edges():
    workflow = create_valid_workflow()
    workflow.edges.append(
        WorkflowEdge(
            id="edge-4",
            source="start",
            target="decision-1",
        )
    )

    assert "INVALID_START_CONNECTIONS" in get_error_codes(workflow)


def test_start_node_cannot_have_branch():
    workflow = create_valid_workflow()
    workflow.edges[0].branch = BranchType.YES

    assert "INVALID_START_BRANCH" in get_error_codes(workflow)


def test_start_node_must_connect_to_decision():
    workflow = create_valid_workflow()
    workflow.edges[0].target = "terminal-1"

    assert "INVALID_START_TARGET" in get_error_codes(workflow)


# --------------------------------------------------
# Decision node validation
# --------------------------------------------------


def test_missing_decision_node():
    workflow = create_valid_workflow()
    workflow.nodes = [node for node in workflow.nodes if node.type != NodeType.DECISION]

    assert "MISSING_DECISION_NODE" in get_error_codes(workflow)


def test_missing_yes_branch():
    workflow = create_valid_workflow()
    workflow.edges = [edge for edge in workflow.edges if edge.branch != BranchType.YES]

    assert "INVALID_YES_BRANCH" in get_error_codes(workflow)


def test_missing_no_branch():
    workflow = create_valid_workflow()
    workflow.edges = [edge for edge in workflow.edges if edge.branch != BranchType.NO]

    assert "INVALID_NO_BRANCH" in get_error_codes(workflow)


def test_decision_edge_requires_branch():
    workflow = create_valid_workflow()
    workflow.edges[1].branch = None

    assert "MISSING_DECISION_BRANCH" in get_error_codes(workflow)


def test_duplicate_yes_branch():
    workflow = create_valid_workflow()
    workflow.edges.append(
        WorkflowEdge(
            id="edge-4",
            source="decision-1",
            target="terminal-1",
            branch=BranchType.YES,
        )
    )

    assert "INVALID_YES_BRANCH" in get_error_codes(workflow)


def test_duplicate_no_branch():
    workflow = create_valid_workflow()
    workflow.edges.append(
        WorkflowEdge(
            id="edge-4",
            source="decision-1",
            target="terminal-2",
            branch=BranchType.NO,
        )
    )

    assert "INVALID_NO_BRANCH" in get_error_codes(workflow)


# --------------------------------------------------
# Terminal node validation
# --------------------------------------------------


def test_missing_terminal_node():
    workflow = create_valid_workflow()
    workflow.nodes = [node for node in workflow.nodes if node.type != NodeType.TERMINAL]

    assert "NO_TERMINAL_PATH" in get_error_codes(workflow)


def test_terminal_node_cannot_have_outgoing_edges():
    workflow = create_valid_workflow()
    workflow.edges.append(
        WorkflowEdge(
            id="edge-4",
            source="terminal-1",
            target="terminal-2",
        )
    )

    assert "INVALID_EDGE_SOURCE" in get_error_codes(workflow)


# --------------------------------------------------
# Edge reference validation
# --------------------------------------------------


def test_unknown_edge_source():
    workflow = create_valid_workflow()
    workflow.edges.append(
        WorkflowEdge(
            id="edge-4",
            source="unknown-node",
            target="terminal-1",
            branch=BranchType.YES,
        )
    )

    result = Validation_Workflow(workflow)

    unknown_source_errors = [
        error for error in result.errors if error.code == "UNKNOWN_EDGE_SOURCE"
    ]

    assert len(unknown_source_errors) == 1
    assert unknown_source_errors[0].edge_id == "edge-4"


def test_unknown_edge_target():
    workflow = create_valid_workflow()
    workflow.edges.append(
        WorkflowEdge(
            id="edge-4",
            source="decision-1",
            target="unknown-node",
            branch=BranchType.YES,
        )
    )

    result = Validation_Workflow(workflow)

    unknown_target_errors = [
        error for error in result.errors if error.code == "UNKNOWN_EDGE_TARGET"
    ]

    assert len(unknown_target_errors) == 1
    assert unknown_target_errors[0].edge_id == "edge-4"


def test_edge_cannot_target_start_node():
    workflow = create_valid_workflow()
    workflow.edges.append(
        WorkflowEdge(
            id="edge-4",
            source="decision-1",
            target="start",
            branch=BranchType.YES,
        )
    )

    result = Validation_Workflow(workflow)

    invalid_target_errors = [
        error for error in result.errors if error.code == "INVALID_EDGE_TARGET"
    ]

    assert len(invalid_target_errors) == 1
    assert invalid_target_errors[0].edge_id == "edge-4"


def test_invalid_edge_does_not_count_as_valid_decision_branch():
    workflow = create_valid_workflow()

    # Remove the original YES edge.
    workflow.edges = [edge for edge in workflow.edges if edge.id != "edge-2"]

    # Add an invalid YES edge targeting the start node.
    workflow.edges.append(
        WorkflowEdge(
            id="edge-4",
            source="decision-1",
            target="start",
            branch=BranchType.YES,
        )
    )

    error_codes = get_error_codes(workflow)

    assert "INVALID_EDGE_TARGET" in error_codes
    assert "INVALID_YES_BRANCH" in error_codes


def test_invalid_start_to_terminal_edge_does_not_make_terminal_reachable():
    workflow = create_valid_workflow()

    workflow.edges = [
        WorkflowEdge(
            id="edge-1",
            source="start",
            target="terminal-1",
        ),
        WorkflowEdge(
            id="edge-2",
            source="decision-1",
            target="terminal-2",
            branch=BranchType.YES,
        ),
        WorkflowEdge(
            id="edge-3",
            source="decision-1",
            target="terminal-2",
            branch=BranchType.NO,
        ),
    ]

    result = Validation_Workflow(workflow)

    assert any(error.code == "INVALID_START_TARGET" for error in result.errors)

    assert any(
        error.code == "INVALID_START_CONNECTIONS" and error.node_id == "start"
        for error in result.errors
    )

    assert any(
        error.code == "UNREACHABLE_NODE" and error.node_id == "terminal-1"
        for error in result.errors
    )


# --------------------------------------------------
# Graph validation
# --------------------------------------------------


def test_cycle_detection():
    workflow = create_valid_workflow()
    workflow.edges.append(
        WorkflowEdge(
            id="edge-4",
            source="decision-1",
            target="decision-1",
            branch=BranchType.YES,
        )
    )

    assert "CYCLE_DETECTED" in get_error_codes(workflow)


def test_unreachable_node():
    workflow = create_valid_workflow()

    workflow.nodes.append(
        WorkflowNode(
            id="orphan",
            type=NodeType.TERMINAL,
            label="Unreachable Terminal",
        )
    )

    result = Validation_Workflow(workflow)

    unreachable_errors = [
        error for error in result.errors if error.code == "UNREACHABLE_NODE"
    ]

    assert len(unreachable_errors) == 1
    assert unreachable_errors[0].node_id == "orphan"


def test_node_without_terminal_path():
    workflow = create_valid_workflow()

    workflow.nodes.append(
        WorkflowNode(
            id="orphan",
            type=NodeType.DECISION,
            label="Disconnected decision",
        )
    )

    result = Validation_Workflow(workflow)

    terminal_path_errors = [
        error for error in result.errors if error.code == "NO_TERMINAL_PATH"
    ]

    assert any(error.node_id == "orphan" for error in terminal_path_errors)


# --------------------------------------------------
# Pydantic model validation
# --------------------------------------------------


def test_empty_workflow_name_rejected():
    with pytest.raises(ValidationError):
        WorkflowDefinition(
            name="",
            nodes=[WorkflowNode(id="start", type=NodeType.START, label="Start")],
        )


def test_empty_node_list_rejected():
    with pytest.raises(ValidationError):
        WorkflowDefinition(name="Empty Workflow", nodes=[])


def test_empty_node_id_rejected():
    with pytest.raises(ValidationError):
        WorkflowNode(id="", type=NodeType.START, label="Start")


def test_empty_node_label_rejected():
    with pytest.raises(ValidationError):
        WorkflowNode(id="start", type=NodeType.START, label="")
