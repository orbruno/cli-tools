"""Exit codes for semantic error classification."""

from enum import IntEnum


class ExitCode(IntEnum):
    SUCCESS = 0
    FAILURE = 1
    ARGUMENT_MISUSE = 2
    VALIDATION_ERROR = 3
    DOMAIN_ERROR = 4
