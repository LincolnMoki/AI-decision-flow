from collections import deque

from app.domain.workflows.models import (
    BranchType,
    NodeType,
    WorkflowDefinition,
    WorkflowValidationIssue,
    WorkflowValidationResult,
)


def Validation_Workflow(Workflow: WorkflowDefinition) -> WorkflowValidationResult:
    errors: list[WorkflowValidationIssue] = []

    def add_error(
        code: str,
        message: str,
        node_id: str | None = None,
        edge_id: str | None = None,
    ) -> None:
        errors.append(
            WorkflowValidationIssue(
                code=code,
                message=message,
                node_id=node_id,
                edge_id=edge_id,
            )
        )

    # 1.Check node IDs and Build the node lookup
    nodes_by_id = {}

    for node in Workflow.nodes:
        if node.id in nodes_by_id:
            add_error(
                "DUPLICATE_NODE_ID",
                f"Node ID '{node.id}' is duplicated.",
                node_id=node.id,
            )
        else:
            nodes_by_id[node.id] = node

    # 2. Check edge IDs and Build the edge lookup
    seen_edge_ids = set()

    for edge in Workflow.edges:
        if edge.id in seen_edge_ids:
            add_error(
                "DUPLICATE_EDGE_ID",
                f"Edge ID '{edge.id}' is duplicated.",
                edge_id=edge.id,
            )
        else:
            seen_edge_ids.add(edge.id)

    # 3. Check start and decision node counts.
    start_nodes = [node for node in nodes_by_id.values() if node.type == NodeType.START]

    decision_nodes = [
        node for node in nodes_by_id.values() if node.type == NodeType.DECISION
    ]

    terminal_nodes = [
        node for node in nodes_by_id.values() if node.type == NodeType.TERMINAL
    ]

    if len(start_nodes) != 1:
        add_error(
            "INVALID_START_COUNT",
            "A workflow must have exactly one start node.",
        )

    if not decision_nodes:
        add_error(
            "MISSING_DECISION_NODE",
            "A workflow must have at least one decision node.",
        )

    # Build adjacency structure for graph analysis
    adjacency = {node_id: [] for node_id in nodes_by_id}
    reverse_adjacency = {node_id: [] for node_id in nodes_by_id}
    outgoing_edges = {node_id: [] for node_id in nodes_by_id}

    # 4. Validate references and node connections.
    for edge in Workflow.edges:
        source = nodes_by_id.get(edge.source)
        target = nodes_by_id.get(edge.target)

        if source is None:
            add_error(
                "UNKNOWN_EDGE_SOURCE",
                f"Edge references unknown '{edge.source}'.",
                edge_id=edge.id,
            )

        if target is None:
            add_error(
                "UNKNOWN_EDGE_TARGET",
                f"Edge references unknown '{edge.target}'.",
                edge_id=edge.id,
            )

        if source is None or target is None:
            continue

        if source.type == NodeType.TERMINAL:
            add_error(
                "INVALID_EDGE_SOURCE",
                "Terminal nodes cannot have outgoing edges.",
                edge_id=edge.id,
            )
            continue

        if target.type == NodeType.START:
            add_error(
                "INVALID_EDGE_TARGET",
                "Edges cannot target a start node.",
                edge_id=edge.id,
            )
            continue

        if source.type == NodeType.START:
            if edge.branch is not None:
                add_error(
                    "INVALID_START_BRANCH",
                    "Start nodes cannot have branches.",
                    edge_id=edge.id,
                )

            if target.type != NodeType.DECISION:
                add_error(
                    "INVALID_START_TARGET",
                    "A start node must connect to a decision node.",
                    edge_id=edge.id,
                )
                continue

        elif source.type == NodeType.DECISION:
            if edge.branch is None:
                add_error(
                    "MISSING_DECISION_BRANCH",
                    "Decision edge must specify YES or NO.",
                    edge_id=edge.id,
                )

        outgoing_edges[edge.source].append(edge)

        adjacency[edge.source].append(edge.target)
        reverse_adjacency[edge.target].append(edge.source)

    # 5. Check start and decision outgoing edges
    for node in start_nodes:
        edges = outgoing_edges[node.id]

        if len(edges) != 1:
            add_error(
                "INVALID_START_CONNECTIONS",
                "The start node must have exactly one outgoing edge.",
                node_id=node.id,
            )

    for node in decision_nodes:
        edges = outgoing_edges[node.id]
        branches = [edge.branch for edge in edges]

        if branches.count(BranchType.YES) != 1:
            add_error(
                "INVALID_YES_BRANCH",
                "Each decision node must have exactly one YES edge",
                node_id=node.id,
            )

        if branches.count(BranchType.NO) != 1:
            add_error(
                "INVALID_NO_BRANCH",
                "Each decision node must have exactly one NO edge",
                node_id=node.id,
            )

    # 6. Detect cycles using khan's topological sorting algorithm
    indegree = {node_id: 0 for node_id in nodes_by_id}

    for targets in adjacency.values():
        for target_id in targets:
            indegree[target_id] += 1

    queue = deque(node_id for node_id, degree in indegree.items() if degree == 0)

    visited_count = 0

    while queue:
        node_id = queue.popleft()
        visited_count += 1

        for target_id in adjacency[node_id]:
            indegree[target_id] -= 1

            if indegree[target_id] == 0:
                queue.append(target_id)

    if visited_count != len(nodes_by_id):
        add_error(
            "CYCLE_DETECTED",
            "The workflow must be a directed acyclic graph (DAG).",
        )

    # 7.Check that every node is reachable from the start
    if len(start_nodes) == 1:
        start_id = start_nodes[0].id
        reachable = set()
        queue = deque([start_id])

        while queue:
            node_id = queue.popleft()

            if node_id in reachable:
                continue

            reachable.add(node_id)
            queue.extend(adjacency[node_id])

        for node_id in nodes_by_id:
            if node_id not in reachable:
                add_error(
                    "UNREACHABLE_NODE",
                    f"Node '{node_id}' is not reachable from the start node.",
                    node_id=node_id,
                )

    # 8. Check that every node can reach a terminal node.
    can_reach_terminal = set()
    queue = deque(node.id for node in terminal_nodes)

    while queue:
        node_id = queue.popleft()

        if node_id in can_reach_terminal:
            continue

        can_reach_terminal.add(node_id)
        queue.extend(reverse_adjacency[node_id])

    for node_id in nodes_by_id:
        if node_id not in can_reach_terminal:
            add_error(
                "NO_TERMINAL_PATH",
                f"Node '{node_id}' cannot reach a terminal node",
                node_id=node_id,
            )

    return WorkflowValidationResult(
        valid=not errors,
        errors=errors,
    )
