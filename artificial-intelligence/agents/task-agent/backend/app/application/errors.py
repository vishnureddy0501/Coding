class AgentUnavailableError(Exception):
    """Raised when an external model failure prevents an agent response."""


class PermissionDeniedError(Exception):
    """Raised when an authenticated role cannot perform an application action."""


class ApprovalNotFoundError(Exception):
    """Raised when an approval is absent from the actor's workspace."""


class ApprovalConflictError(Exception):
    """Raised when an approval was already decided, expired, or changed."""
