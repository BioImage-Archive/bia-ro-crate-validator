import logging
from enum import StrEnum
from pathlib import Path
from types import SimpleNamespace

from bia_ro_crate.core.parser.base_parser import ValidationExceptionGroup
from bia_ro_crate.core.parser.ro_crate_parser import ROCrateParser
from bia_ro_crate.core.validation import Severity
from bia_ro_crate.validator.profiles import ValidationProfile

logger = logging.getLogger("__main__." + __name__)
logging.getLogger().setLevel(logging.INFO)
logging.getLogger("rdflib").setLevel(logging.ERROR)


class ValidationResponseMode(StrEnum):
    error = "error"
    report = "report"


def _log_issues(parser: ROCrateParser, max_issue_count: int = 10) -> None:
    logger_by_severity = {
        level: logger.__getattribute__(str(level).lower()) for level in Severity
    }

    for issue in parser.issues[:max_issue_count]:
        log_fn = logger_by_severity.get(issue.severity)
        if log_fn is not None:
            log_fn(issue.format_message())

    if len(parser.issues) > max_issue_count:
        summary = {
            50: 0,
            40: 0,
            30: 0,
            20: 0,
            10: 0,
        }
        for issue in parser.issues[max_issue_count:]:
            summary[issue.severity] += 1
        if summary[40] > 0:
            logger.error(
                f"And an additional {len(parser.issues[max_issue_count:])} issues, including {summary[40]} errors, and {summary[30]} warnings."
            )
        elif summary[30] > 0:
            logger.warning(
                f"And an additional {len(parser.issues[max_issue_count:])} issues, including {summary[30]} warnings."
            )

def _report_issues(parser: ROCrateParser) -> dict[str, None | dict[str, list[dict]]]:
    report_by_severity = {str(level): [] for level in Severity}
    highest_error_level = 0

    for issue in parser.issues:
        report_by_severity[str(issue.severity)].append(issue.to_dict())
        if issue.severity > highest_error_level:
            highest_error_level = issue.severity

    report = {
        "highest_error_level": (
            str(highest_error_level) if highest_error_level else None
        ),
        "issues": report_by_severity,
    }

    return report


def bia_roc_validation(
    ro_crate_directory: Path,
    validation_mode: ValidationResponseMode = ValidationResponseMode.error,
    profile: ValidationProfile | str | None = None,
    issue_log_count: int = 10,
):
    if profile is not None:
        profile = ValidationProfile(profile)
    ro_crate_parser = ROCrateParser(ro_crate_directory)
    profile_issues = []
    validation_failed = False

    try:
        try:
            ro_crate_parser.parse()
            submission = ro_crate_parser.result
        except ValidationExceptionGroup:
            validation_failed = True
        except (OSError, ValueError, KeyError, UnicodeError) as exc:
            if profile is None:
                raise
            from bia_ro_crate.core.validation.validation_error import ValidationError

            profile_issues.append(
                ValidationError(
                    message=f"Unable to parse the submission: {exc}",
                    severity=Severity.ERROR,
                )
            )
            validation_failed = True

        if not validation_failed and profile == ValidationProfile.bia_submission_v0:
            from bia_ro_crate.validator.profiles.bia_submission_v0 import (
                SubmissionChecks,
            )

            profile_issues = SubmissionChecks(submission).run()
            validation_failed = any(
                issue.severity >= Severity.ERROR for issue in profile_issues
            )
    finally:
        issues = SimpleNamespace(issues=ro_crate_parser.issues + profile_issues)
        _log_issues(issues, issue_log_count)

    if validation_mode == ValidationResponseMode.report:
        return _report_issues(issues)
    if validation_failed:
        raise SystemExit(1)
