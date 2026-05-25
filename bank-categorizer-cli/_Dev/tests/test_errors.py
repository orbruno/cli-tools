"""Tests for app.errors — exit code values."""

from app.errors import ExitCode


def test_success_is_zero():
    assert ExitCode.SUCCESS == 0


def test_failure_is_one():
    assert ExitCode.FAILURE == 1


def test_argument_misuse_is_two():
    assert ExitCode.ARGUMENT_MISUSE == 2


def test_validation_error_is_three():
    assert ExitCode.VALIDATION_ERROR == 3


def test_domain_error_is_four():
    assert ExitCode.DOMAIN_ERROR == 4


def test_exit_codes_are_ordered():
    codes = [
        ExitCode.SUCCESS,
        ExitCode.FAILURE,
        ExitCode.ARGUMENT_MISUSE,
        ExitCode.VALIDATION_ERROR,
        ExitCode.DOMAIN_ERROR,
    ]
    assert codes == sorted(codes)
