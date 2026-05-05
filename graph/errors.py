"""FlowForge Pipeline Errors."""


class StageExecutionError(Exception):
    """Error during pipeline stage execution."""

    def __init__(self, message: str, phase: str, original: Exception = None):
        self.message = message
        self.phase = phase
        self.original = original
        super().__init__(f"[{phase}] {message}")


class AgentError(Exception):
    """Error during agent execution."""

    def __init__(self, message: str, task: str, original: Exception = None):
        self.message = message
        self.task = task
        self.original = original
        super().__init__(f"[agent:{task}] {message}")


class GateError(Exception):
    """Error during human gate."""

    def __init__(self, message: str, gate_name: str):
        self.message = message
        self.gate_name = gate_name
        super().__init__(f"[gate:{gate_name}] {message}")