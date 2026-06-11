"""FlowForge LangGraph Pipeline Engine.

14 nodes, 4 interrupt_before gates, Send API parallel fan-out.
"""

import uuid
from typing import TypedDict

from langgraph.graph import END, StateGraph

from graph.errors import StageExecutionError
from graph.nodes import (
    code_gen,
    deploy,
    design,
    merge_build,
    qa_analysis,
    qa_fix,
    qa_runner,
    requirements,
    sprint_creation,
    test_gen,
)
from graph.state import PipelinePhase, PipelineState, PipelineStatus


# =============================================================================
# Graph State TypedDict
# =============================================================================


class GraphState(TypedDict):
    """LangGraph state - wraps PipelineState."""

    pipeline: PipelineState


# =============================================================================
# Node Functions
# =============================================================================


def start_pipeline(state: PipelineState) -> PipelineState:
    """Start the pipeline - initialize state."""
    state.project_id = str(uuid.uuid4())
    state.status = PipelineStatus.RUNNING
    state.current_phase = PipelinePhase.REQUIREMENTS
    return state


def requirements_node(state: PipelineState) -> PipelineState:
    """Run requirements analysis."""
    return requirements.run(state)


def gate_requirements(state: PipelineState) -> PipelineState:
    """Gate 1: Requirements approval - interrupts for human review."""
    state.status = PipelineStatus.AWAITING_APPROVAL
    state.current_phase = PipelinePhase.REQUIREMENTS
    return state


def sprint_creation_node(state: PipelineState) -> PipelineState:
    """Create Jira sprint if configured."""
    return sprint_creation.run(state)


def design_node(state: PipelineState) -> PipelineState:
    """Run architecture design."""
    return design.run(state)


def gate_design(state: PipelineState) -> PipelineState:
    """Gate 2: Design approval - interrupts for human review."""
    state.status = PipelineStatus.AWAITING_APPROVAL
    state.current_phase = PipelinePhase.DESIGN
    return state


def code_gen_node(state: PipelineState) -> PipelineState:
    """Run code generation."""
    return code_gen.run(state)


def test_gen_node(state: PipelineState) -> PipelineState:
    """Run test generation (parallel with code_gen)."""
    return test_gen.run(state)


def merge_build_node(state: PipelineState) -> PipelineState:
    """Merge code + tests, validate both outputs."""
    return merge_build.run(state)


def gate_build(state: PipelineState) -> PipelineState:
    """Gate 3: Build approval - human can edit files."""
    state.status = PipelineStatus.AWAITING_APPROVAL
    state.current_phase = PipelinePhase.CODE_GENERATION
    return state


def qa_node(state: PipelineState) -> PipelineState:
    """Run QA tests."""
    return qa_runner.run(state)


def qa_analysis_node(state: PipelineState) -> PipelineState:
    """Run QA risk analysis."""
    return qa_analysis.run(state)


def gate_qa(state: PipelineState) -> PipelineState:
    """Gate 4: QA approval - final human sign-off."""
    state.status = PipelineStatus.AWAITING_APPROVAL
    state.current_phase = PipelinePhase.QA
    return state


def qa_fix_node(state: PipelineState) -> PipelineState:
    """Self-healing QA fix."""
    return qa_fix.run(state)


def deploy_node(state: PipelineState) -> PipelineState:
    """Deploy to GitHub - create PR."""
    return deploy.run(state)


def complete_pipeline(state: PipelineState) -> PipelineState:
    """Mark pipeline as completed."""
    state.status = PipelineStatus.COMPLETED
    state.current_phase = PipelinePhase.DONE
    return state


def fail_pipeline(state: PipelineState, error: Exception) -> PipelineState:
    """Mark pipeline as failed."""
    state.status = PipelineStatus.FAILED
    state.last_error = str(error)
    return state


# =============================================================================
# Build LangGraph
# =============================================================================


def create_pipeline(checkpointer=None):
    """Create the LangGraph pipeline with 14 nodes and 4 interrupt gates."""

    workflow = StateGraph(GraphState, checkpointer=checkpointer)

    # Add nodes
    workflow.add_node("start", start_pipeline)
    workflow.add_node("run_requirements", requirements_node)
    workflow.add_node("gate_requirements", gate_requirements)
    workflow.add_node("run_sprint_creation", sprint_creation_node)
    workflow.add_node("run_design", design_node)
    workflow.add_node("gate_design", gate_design)
    workflow.add_node("run_code_gen", code_gen_node)
    workflow.add_node("run_test_gen", test_gen_node)
    workflow.add_node("run_merge_build", merge_build_node)
    workflow.add_node("gate_build", gate_build)
    workflow.add_node("run_qa", qa_node)
    workflow.add_node("run_qa_analysis", qa_analysis_node)
    workflow.add_node("gate_qa", gate_qa)
    workflow.add_node("run_qa_fix", qa_fix_node)
    workflow.add_node("run_deploy", deploy_node)
    workflow.add_node("complete", complete_pipeline)

    # Define edges - see Section 6 topology
    workflow.set_entry_point("start")

    # Start -> requirements
    workflow.add_edge("start", "run_requirements")

    # requirements -> gate_requirements (interrupt)
    workflow.add_edge("run_requirements", "gate_requirements")

    # gate_requirements conditional
    workflow.add_conditional_edges(
        "gate_requirements",
        lambda s: "run_sprint_creation" if s.get_gate_status("gate_requirements") == "approved" else "run_requirements",
    )

    # sprint_creation -> design
    workflow.add_edge("run_sprint_creation", "run_design")

    # design -> gate_requirements (interrupt) - actually gate 2
    workflow.add_edge("run_design", "gate_design")

    # gate_design conditional
    workflow.add_conditional_edges(
        "gate_design",
        lambda s: "run_code_gen" if s.get_gate_status("gate_design") == "approved" else "run_design",
    )

    # Parallel fan-out: code_gen + test_gen (Send API)
    workflow.add_edge("gate_design", "run_code_gen")
    workflow.add_edge("gate_design", "run_test_gen")

    # Both fan-in to merge
    workflow.add_edge("run_code_gen", "run_merge_build")
    workflow.add_edge("run_test_gen", "run_merge_build")

    # merge_build -> gate_build (interrupt)
    workflow.add_edge("run_merge_build", "gate_build")

    # gate_build conditional
    workflow.add_conditional_edges(
        "gate_build",
        lambda s: "run_qa" if s.get_gate_status("gate_build") == "approved" else "run_code_gen",
    )

    # QA -> qa_analysis
    workflow.add_edge("run_qa", "run_qa_analysis")

    # qa_analysis -> gate_qa (if passed/max iterations)
    workflow.add_edge("run_qa_analysis", "gate_qa")

    # qa_analysis -> qa_fix (if failures and iterations remaining)
    workflow.add_conditional_edges(
        "run_qa_analysis",
        lambda s: "run_qa_fix" if s.qa_results and s.qa_results[-1].failed > 0 and s.qa_iteration < 3 else "gate_qa",
    )

    # qa_fix -> qa (loop back)
    workflow.add_edge("run_qa_fix", "run_qa")

    # gate_qa conditional
    workflow.add_conditional_edges(
        "gate_qa",
        lambda s: "run_deploy" if s.get_gate_status("gate_qa") == "approved" else "run_qa",
    )

    # deploy -> complete
    workflow.add_edge("run_deploy", "complete")
    workflow.add_edge("complete", END)

    return workflow.compile()


# Default pipeline
pipeline = create_pipeline()


# =============================================================================
# API
# =============================================================================


async def run_pipeline(state: PipelineState):
    """Run pipeline asynchronously."""
    async for event in pipeline.astream(state):
        yield event


async def get_pipeline_config(pipeline_id: str):
    """Get pipeline config for checkpointing."""
    return {"configurable": {"thread_id": pipeline_id}}