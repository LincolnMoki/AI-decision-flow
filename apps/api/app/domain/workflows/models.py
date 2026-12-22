from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class NodeType(StrEnum):
    START = "start"
    DECISION = "decision"
    TERMINAL = "terminal"


class BranchType(StrEnum):
    YES = "YES"
    NO = "NO"


class WorkflowNode(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1)
    type: NodeType
    label: str = Field(min_length=1)


class WorkflowEdge(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1)
    source: str = Field(min_length=1)
    target: str = Field(min_length=1)
    branch: BranchType | None = None


class WorkflowDefinition(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    nodes: list[WorkflowNode] = Field(min_length=1)
    edges: list[WorkflowEdge] = Field(default_factory=list)


class WorkflowValidationIssue(BaseModel):
    code: str
    message: str
    node_id: str | None = None
    edge_id: str | None = None


class WorkflowValidationResult(BaseModel):
    valid: bool
    errors: list[WorkflowValidationIssue] = Field(default_factory=list)
