def safe_error(exc: Exception) -> str:
    """Return a stable error label, not provider exception details or secrets."""
    return f"adapter_failure:{type(exc).__name__}"
