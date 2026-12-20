from __future__ import annotations

from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.python_namespace_file_selection import PythonNamespaceFileSelection
from tools.lint.python_namespace_holder_modules import PythonNamespaceHolderModules
from tools.lint.python_namespace_style import PythonNamespaceStyle


def _write( root: Path, relative_path: str, source: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( source )
   return path


def _project( tmp_path: Path, monkeypatch: pytest.MonkeyPatch, config: str ) -> None:
   monkeypatch.setattr( PythonNamespaceStyle, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonNamespaceFileSelection, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonNamespaceHolderModules, 'ROOT', tmp_path )
   _write( tmp_path, 'pyproject.toml', config )


def Test_LoadConfig_TestProjectConfig_ExpectNamespaceSettings() -> None:
   assert 'tools/lint/**/*.py' in PythonNamespaceStyle.load_config()[ 'include' ]


def Test_CollectViolations_TestExcludedViolation_ExpectSkipped(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project( tmp_path, monkeypatch, '' )
   _write( tmp_path, 'api/paths.py', 'class Paths():\n   pass\n' )
   _write( tmp_path, 'api/sample.py', 'from api.paths import get_path\n' )
   _write( tmp_path, 'api/skipped.py', 'from api.paths import get_path\n' )

   violations = PythonNamespaceStyle.collect_violations(
      [ 'api/**/*.py' ],
      [ 'api/skipped.py' ],
      { 'paths': 'Paths' } )

   assert violations == [ AppStringProvider.format(
      'lint.messages.namespaceImport',
      path='api/sample.py',
      line=1,
      name='get_path',
      module='paths',
      className='Paths' ) ]


def Test_ReportViolations_TestNoViolations_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNamespaceStyle.report_violations( [] ) == 0
   assert capsys.readouterr().out == ''


def Test_ReportViolations_TestViolations_ExpectFailureAndReport(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNamespaceStyle.report_violations( [ 'first', 'second' ] ) == 1
   assert capsys.readouterr().out.splitlines() == [
      'first',
      'second',
      '',
      AppStringProvider.format(
         'lint.messages.foundNamespaceViolations',
         count=2 ).strip(),
   ]


def Test_Main_TestCleanProject_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNamespaceStyle.main() == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestTemporaryProjectWithViolations_ExpectFailureAndReport(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project(
      tmp_path,
      monkeypatch,
      '[tool.tzg_python_namespace_style]\ninclude = [ \'api/**/*.py\' ]\nexclude = [ \'api/skipped.py\' ]\n' )
   _write( tmp_path, 'api/paths.py', 'class Paths():\n   pass\n' )
   _write( tmp_path, 'api/sample.py', 'from api.paths import get_path\n' )
   _write( tmp_path, 'api/skipped.py', 'from api.paths import get_path\n' )

   assert PythonNamespaceStyle.main() == 1
   assert capsys.readouterr().out.splitlines() == [
      AppStringProvider.format(
         'lint.messages.namespaceImport',
         path='api/sample.py',
         line=1,
         name='get_path',
         module='paths',
         className='Paths' ),
      '',
      AppStringProvider.format(
         'lint.messages.foundNamespaceViolations',
         count=1 ).strip(),
   ]


def Test_Main_TestMissingConfig_ExpectDefaultIncludes(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project( tmp_path, monkeypatch, '' )
   _write( tmp_path, 'api/paths.py', 'class Paths():\n   pass\n' )
   _write( tmp_path, 'tests/sample_tests.py', 'from api.paths import get_path\n' )
   _write( tmp_path, 'tools/checks/check_sample.py', 'from api.paths import get_path\n' )
   _write( tmp_path, 'tools/fix/fix_sample.py', 'from api.paths import get_path\n' )
   _write( tmp_path, 'tools/lint/lint_sample.py', 'from api.paths import get_path\n' )

   assert PythonNamespaceStyle.main() == 1
   assert capsys.readouterr().out.splitlines()[ -1 ] == AppStringProvider.format(
      'lint.messages.foundNamespaceViolations',
      count=3 ).strip()
