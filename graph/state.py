"""FlowForge Pipeline State - All models, enums, and PipelineState."""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# =============================================================================
# Enums (Section 15)
# =============================================================================


class PipelineStatus(str, Enum):
    """Pipeline run status."""

    PENDING = "pending"
    RUNNING = "running"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    ROLLED_BACK = "rolled_back"


class PipelinePhase(str, Enum):
    """Current pipeline phase."""

    REQUIREMENTS = "requirements"
    DESIGN = "design"
    CODE_GENERATION = "code_generation"
    TEST_GENERATION = "test_generation"
    QA = "qa"
    DEPLOY = "deploy"
    DONE = "done"


class ApprovalDecision(str, Enum):
    """Human gate decision."""

    APPROVED = "approved"
    REJECTED = "rejected"
    REVISION_REQUESTED = "revision_requested"
    PENDING = "pending"


class QARiskLevel(str, Enum):
    """QA risk assessment."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DeployStatus(str, Enum):
    """Deployment status."""

    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


# =============================================================================
# Sub-Models (Section 6)
# =============================================================================


class UserStory(BaseModel):
    """User story from requirements analysis."""

    id: str
    title: str
    description: str
    acceptance_criteria: list[str] = Field(default_factory=list)
    priority: str = Field(default="medium", description="critical | high | medium | low")
    story_points: int = Field(default=1)
    tags: list[str] = Field(default_factory=list)


class DesignDoc(BaseModel):
    """System architecture design document."""

    id: str
    title: str
    summary: str
    architecture_diagram: str = Field(default="", description="Mermaid chart string")
    components: list[dict] = Field(default_factory=list)
    data_models: list[dict] = Field(default_factory=list)
    api_contracts: list[dict] = Field(default_factory=list)
    tech_stack: dict = Field(default_factory=dict)
    risks: list[dict] = Field(default_factory=list)


class GeneratedFile(BaseModel):
    """AI-generated code file."""

    path: str = Field(description="e.g., src/auth/login.py")
    content: str
    language: str = Field(description="python | typescript | sql | yaml | ...")
    ai_reasoning: str = Field(default="")


class TestCase(BaseModel):
    """AI-generated test case."""

    name: str
    file_path: str
    content: str = Field(description="full pytest code")
    test_type: str = Field(description="unit | integration | e2e | negative")
    target_story_id: str


class QAResults(BaseModel):
    """QA test run results."""

    passed: int = 0
    failed: int = 0
    errors: int = 0
    failed_test_details: list[dict] = Field(default_factory=list)


class HumanApproval(BaseModel):
    """Human gate approval record."""

    gate_name: str
    decision: ApprovalDecision
    reviewer: Optional[str] = None
    notes: Optional[str] = None
    decided_at: Optional[datetime] = None


class StageCost(BaseModel):
    """Token and cost breakdown per stage."""

    task: str
    tokens_in: int = 0
    tokens_out: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0


class DeployResult(BaseModel):
    """Deploy agent output."""

    status: str
    summary: str
    services_affected: list[str] = Field(default_factory=list)
    pr_references: list[str] = Field(default_factory=list)
    rollback_note: str = ""


# =============================================================================
# Pipeline State (Section 6)
# =============================================================================


class PipelineState(BaseModel):
    """Complete pipeline state - passed through LangGraph."""

    # Identity
    project_id: str = Field(description="Primary key (UUID)")
    project_name: str = Field(default="", description="Human display name")
    app_name: str = Field(default="", description="Required at start, 2-100 chars")
    repo: str = Field(default="", description="org/repo format")

    # Core data
    raw_requirements: str = Field(default="", description="Original input text")
    user_stories: list[UserStory] = Field(default_factory=list)
    design_doc: Optional[DesignDoc] = None
    generated_files: list[GeneratedFile] = Field(default_factory=list)
    developer_files: list[GeneratedFile] = Field(default_factory=list, description="Human edits at gate_build")
    test_cases: list[TestCase] = Field(default_factory=list)
    qa_results: list[QAResults] = Field(default_factory=list)
    deploy_summary: dict = Field(default_factory=dict)

    # Human approvals
    human_approvals: dict[str, HumanApproval] = Field(default_factory=dict)

    # Status tracking
    current_phase: PipelinePhase = Field(default=PipelinePhase.REQUIREMENTS)
    status: PipelineStatus = Field(default=PipelineStatus.PENDING)
    requirements_iteration: int = Field(default=0, description="Revision counter")
    qa_iteration: int = Field(default=0, description="Auto-fix counter")
    last_error: Optional[str] = None
    error_phase: Optional[PipelinePhase] = None

    # Deployment data
    branch_name: str = ""
    pr_url: str = ""

    # Cost tracking
    stage_costs: dict[str, StageCost] = Field(default_factory=dict)

    # Metadata
    metadata: dict = Field(default_factory=dict, description="notification_channel, jira_project_key, etc.")

    # Timestamps
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    def get_total_cost(self) -> float:
        """Calculate total cost in USD."""
        return sum(cost.cost_usd for cost in self.stage_costs.values())

    def get_gate_status(self, gate_name: str) -> Optional[HumanApproval]:
        """Get approval status for a specific gate."""
        return self.human_approvals.get(gate_name)

    def is_at_gate(self, gate_name: str) -> bool:
        """Check if pipeline is awaiting a specific gate."""
        return self.status == PipelineStatus.AWAITING_APPROVAL and self.current_phase.value == gate_name


# =============================================================================
# Request/Response Models
# =============================================================================


class PipelineStartRequest(BaseModel):
    """Request to start a new pipeline."""

    app_name: str = Field(min_length=2, max_length=100)
    repo: str = Field(pattern=r"^[a-zA-Z0-9._-]+/[a-zA-Z0-9._-]+$")
    raw_text: Optional[str] = None
    md_content: Optional[str] = None
    jira_ticket_id: Optional[str] = None


class ApprovalRequest(BaseModel):
    """Request to approve/reject a gate."""

    pipeline_id: str
    gate_name: str
    approved: bool
    notes: Optional[str] = None
    reviewer: Optional[str] = None
    modified_files: list[GeneratedFile] = Field(default_factory=list)


class PipelineStatusResponse(BaseModel):
    """Full pipeline status response."""

    id: str
    status: PipelineStatus
    phase: PipelinePhase
    awaiting_gate: Optional[str] = None
    auto_fix_attempts: int = 0
    pr_url: Optional[str] = None
    stage_costs: dict[str, StageCost]
    total_cost_usd: float
    failed_stage: Optional[str] = None
    error_message: Optional[str] = None