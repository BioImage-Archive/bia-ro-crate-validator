from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

from bia_ro_crate.core.parser.ro_crate_parser import ROCrateParser
from bia_ro_crate.core.parser.tsv_metadata_parser import TSVMetadataParser


@pytest.fixture(scope="module")
def file_path_issues():
    crate = (
        Path(__file__).parent
        / "validator/input_ro_crate/test_file_list_invalid_characters"
    )
    parser = ROCrateParser(crate, check_file_paths=True)
    with pytest.raises(ExceptionGroup):
        parser.parse()
    return [issue for issue in parser.issues if "Invalid file path" in issue.message]


def test_path_checks_are_disabled_by_default():
    crate = (
        Path(__file__).parent
        / "validator/input_ro_crate/test_file_list_invalid_characters"
    )
    parser = ROCrateParser(crate)
    parser.parse()
    assert not [
        issue for issue in parser.issues if "Invalid file path" in issue.message
    ]


def test_path_checks_can_be_enabled_through_cli():
    from typer.testing import CliRunner
    from bia_ro_crate.cli import bia_ro_crate

    crate = (
        Path(__file__).parent
        / "validator/input_ro_crate/test_file_list_invalid_characters"
    )
    runner = CliRunner()
    assert runner.invoke(bia_ro_crate, ["validate", str(crate)]).exit_code == 0
    assert (
        runner.invoke(
            bia_ro_crate, ["validate", str(crate), "--check-file-paths"]
        ).exit_code
        == 1
    )


@pytest.mark.parametrize("enabled", [False, True])
def test_python_api_applies_optional_path_checks(enabled):
    from bia_ro_crate.validator import bia_roc_validation

    crate = (
        Path(__file__).parent
        / "validator/input_ro_crate/test_file_list_invalid_characters"
    )
    report = bia_roc_validation(crate, "report", check_file_paths=enabled)
    path_errors = [
        issue
        for issue in report["issues"]["ERROR"]
        if "Invalid file path" in issue["message"]
    ]
    assert len(path_errors) == (6 if enabled else 0)


@pytest.mark.parametrize("enabled", [False, True])
def test_duplicate_file_paths_are_always_rejected(enabled):
    from bia_ro_crate.validator import bia_roc_validation

    crate = (
        Path(__file__).parent / "validator/input_ro_crate/test_file_list_duplicate_path"
    )
    report = bia_roc_validation(crate, "report", check_file_paths=enabled)
    assert any(
        "multiple references to the same file path" in issue["message"]
        for issue in report["issues"]["ERROR"]
    )


@pytest.mark.parametrize(
    "row, path, detail",
    [
        (7, "file+2.tiff", "unsupported character(s): '+'"),
        (8, "a@b[1]\\file", "unsupported character(s): '@', '[', ']', '\\\\'"),
        (10, "../1.tiff", "path resolves outside the RO-Crate directory"),
        (11, "", "the path must not be empty"),
        (12, "café", "unsupported character(s): 'é'"),
        (13, "bad~|~file", "unsupported character(s): '~', '|'"),
    ],
)
def test_invalid_file_paths_are_reported(file_path_issues, row, path, detail):
    matches = [
        issue
        for issue in file_path_issues
        if issue.location_description.endswith(f"row {row}, column file_path")
    ]
    assert len(matches) == 1
    assert repr(path) in matches[0].message
    assert detail in matches[0].message


def test_valid_paths_have_no_errors(file_path_issues):
    # Includes numeric-looking paths, an in-root traversal and a valid row after errors.
    assert len(file_path_issues) == 6
    assert all(
        not issue.location_description.endswith(f"row {row}, column file_path")
        for issue in file_path_issues
        for row in (2, 3, 4, 5, 6, 9, 14)
    )


@pytest.mark.parametrize(
    "path, invalid_characters",
    [("file\nname", ("\n",)), ("file\r\nname", ("\r", "\n"))],
)
def test_newline_characters_are_reported(path, invalid_characters):
    parser = TSVMetadataParser.__new__(TSVMetadataParser)
    parser._file_path_column_id = "path"
    parser._file_list_id = "file_list.tsv"
    parser._parse_issues = []
    columns = {"path": SimpleNamespace(columnName="file_path")}

    parser._validate_file_path_characters(pd.DataFrame({"file_path": [path]}), columns)

    assert len(parser.issues) == 1
    assert repr(path) in parser.issues[0].message
    assert (
        ", ".join(repr(char) for char in invalid_characters) in parser.issues[0].message
    )


def test_containment_with_windows_crate_root():
    parser = TSVMetadataParser.__new__(TSVMetadataParser)
    parser._ro_crate_root = SimpleNamespace(
        absolute=lambda: SimpleNamespace(as_posix=lambda: "C:/data/crate")
    )
    parser._file_path_column_id = "path"
    parser._file_list_id = "file_list.tsv"
    parser._parse_issues = []
    columns = {"path": SimpleNamespace(columnName="file_path")}
    data = pd.DataFrame(
        {
            "file_path": [
                "folder/file.tif",
                "folder/../file.tif",
                "../bad.tif",
                "inside.tif",
            ]
        }
    )

    parser._validate_file_path_containment(data, columns)

    assert len(parser.issues) == 1
    assert "../bad.tif" in parser.issues[0].message
    assert "row 4" in parser.issues[0].location_description
