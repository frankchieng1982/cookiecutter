"""Tests for `--dry-run` functionality.

Verify that dry_run=True mode:
- Does not create any files on disk
- Returns list of paths that would be created
- Does not run hooks
- Does not write replay files
"""

import os
from pathlib import Path

import pytest

from cookiecutter import generate, main


@pytest.fixture
def template_dir():
    """Fixture for the test template directory."""
    return 'tests/test-generate-files'


@pytest.fixture
def context():
    """Fixture for the test context."""
    return {'cookiecutter': {'food': 'pizza'}}


def test_generate_files_dry_run_returns_paths(tmp_path, template_dir, context) -> None:
    """Verify dry_run=True returns list of paths instead of creating them."""
    result = generate.generate_files(
        repo_dir=template_dir,
        context=context,
        output_dir=tmp_path,
        dry_run=True,
    )

    assert isinstance(result, list)
    assert len(result) > 0

    expected_project_dir = str(Path(tmp_path, 'inputpizza'))
    assert any(expected_project_dir in p for p in result)


def test_generate_files_dry_run_does_not_create_files(
    tmp_path, template_dir, context
) -> None:
    """Verify dry_run=True does not create any files on disk."""
    generate.generate_files(
        repo_dir=template_dir,
        context=context,
        output_dir=tmp_path,
        dry_run=True,
    )

    expected_dir = Path(tmp_path, 'inputpizza')
    assert not expected_dir.exists()

    expected_file = Path(tmp_path, 'inputpizza', 'simple.txt')
    assert not expected_file.exists()


def test_generate_files_dry_run_false_creates_files(
    tmp_path, template_dir, context
) -> None:
    """Verify dry_run=False (default) creates files normally."""
    result = generate.generate_files(
        repo_dir=template_dir,
        context=context,
        output_dir=tmp_path,
        dry_run=False,
    )

    assert isinstance(result, str)
    expected_dir = Path(tmp_path, 'inputpizza')
    assert expected_dir.exists()
    assert expected_dir.is_dir()

    expected_file = Path(tmp_path, 'inputpizza', 'simple.txt')
    assert expected_file.exists()
    assert expected_file.is_file()


def test_cookiecutter_dry_run_returns_paths(tmp_path) -> None:
    """Verify main.cookiecutter with dry_run=True returns list of paths."""
    result = main.cookiecutter(
        'tests/fake-repo-pre/',
        no_input=True,
        output_dir=str(tmp_path),
        dry_run=True,
    )

    assert isinstance(result, list)
    assert len(result) > 0


def test_cookiecutter_dry_run_does_not_create_files(tmp_path) -> None:
    """Verify main.cookiecutter with dry_run=True does not create files."""
    main.cookiecutter(
        'tests/fake-repo-pre/',
        no_input=True,
        output_dir=str(tmp_path),
        dry_run=True,
    )

    project_dir = Path(tmp_path, 'fake-project')
    assert not project_dir.exists()


def test_cookiecutter_dry_run_false_creates_files(tmp_path) -> None:
    """Verify main.cookiecutter with dry_run=False creates files normally."""
    result = main.cookiecutter(
        'tests/fake-repo-pre/',
        no_input=True,
        output_dir=str(tmp_path),
        dry_run=False,
    )

    assert isinstance(result, str)
    project_dir = Path(tmp_path, 'fake-project')
    assert project_dir.exists()
    assert project_dir.is_dir()


def test_cookiecutter_dry_run_does_not_run_hooks(mocker, tmp_path) -> None:
    """Verify dry_run=True does not run hooks."""
    mock_run_hook = mocker.patch('cookiecutter.generate.run_hook_from_repo_dir')
    mock_run_pre_prompt = mocker.patch('cookiecutter.main.run_pre_prompt_hook')

    main.cookiecutter(
        'tests/test-pyhooks/',
        no_input=True,
        output_dir=str(tmp_path),
        dry_run=True,
    )

    mock_run_hook.assert_not_called()
    mock_run_pre_prompt.assert_not_called()


def test_cookiecutter_dry_run_does_not_write_replay(mocker, tmp_path) -> None:
    """Verify dry_run=True does not write replay files."""
    mock_dump = mocker.patch('cookiecutter.main.dump')

    main.cookiecutter(
        'tests/fake-repo-pre/',
        no_input=True,
        output_dir=str(tmp_path),
        dry_run=True,
    )

    mock_dump.assert_not_called()


def test_generate_files_dry_run_with_copy_without_render(tmp_path) -> None:
    """Verify dry_run=True handles _copy_without_render files correctly."""
    result = generate.generate_files(
        context={
            'cookiecutter': {
                'repo_name': 'test_copy_without_render',
                'render_test': 'I have been rendered!',
                '_copy_without_render': [
                    '*not-rendered',
                    'rendered/not_rendered.yml',
                    '*.txt',
                ],
            }
        },
        repo_dir='tests/test-generate-copy-without-render',
        output_dir=tmp_path,
        dry_run=True,
    )

    assert isinstance(result, list)
    assert len(result) > 0

    expected_project_dir = str(Path(tmp_path, 'test_copy_without_render'))
    assert any(expected_project_dir in p for p in result)

    expected_dir = Path(tmp_path, 'test_copy_without_render')
    assert not expected_dir.exists()
