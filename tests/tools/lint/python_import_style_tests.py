from __future__ import annotations

from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.python_import_style import PythonImportStyle
from tools.lint.python_lint_paths import PythonLintPaths

FILE_NAME = 'sample.py'
CLEAN_SOURCE = 'import os\nimport sys\n'
UNSORTED_SOURCE = 'import sys\nimport os\n'
SORTED_SOURCE = 'import os\nimport sys\n'
INLINE_SOURCE = 'import os\n\n\ndef f() -> None:\n   import sys\n   return sys\n'
HOISTED_SOURCE = 'import os\nimport sys\n\n\ndef f() -> None:\n   return sys\n'
INLINE_AND_UNSORTED_SOURCE = 'import sys\nimport os\n\n\ndef f() -> None:\n   import json\n   return json\n'
FIXED_INLINE_AND_UNSORTED_SOURCE = 'import json\nimport os\nimport sys\n\n\ndef f() -> None:\n   return json\n'
SYNTAX_ERROR_SOURCE = 'def broken( -> None:\n'
NO_IMPORTS_SOURCE = 'x = 1\n'
CACHE_DIRECTORY = '__pycache__'
EXCLUDED_PATTERN = 'scripts/*.py'
INLINE_LINE = 5
STYLE_EXCLUDE = 'exclude'


def _write( root: Path, relative_path: str, source: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( source )
   return path


def _use_root( tmp_path: Path, monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonImportStyle, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonLintPaths, 'ROOT', tmp_path )


def _inline_violation( path: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.inlineImport',
      path=path,
      line=INLINE_LINE )


def _unsorted_violation( path: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.unsortedImports',
      path=path )


def Test_LoadStyleConfig_TestProjectConfig_ExpectStyleSettings() -> None:
   result = PythonImportStyle.load_style_config()

   assert STYLE_EXCLUDE in result


def Test_LoadStyleConfig_TestMissingConfigFile_ExpectEmptyConfig(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )

   result = PythonImportStyle.load_style_config()

   assert result == {}


def Test_CheckFile_TestCleanSource_ExpectNoViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', False )
   path = _write( tmp_path, FILE_NAME, CLEAN_SOURCE )

   result = PythonImportStyle.check_file( path )

   assert result == []


def Test_CheckFile_TestNoImports_ExpectNoViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', False )
   path = _write( tmp_path, FILE_NAME, NO_IMPORTS_SOURCE )

   result = PythonImportStyle.check_file( path )

   assert result == []


def Test_CheckFile_TestSyntaxError_ExpectNoViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', False )
   path = _write( tmp_path, FILE_NAME, SYNTAX_ERROR_SOURCE )

   result = PythonImportStyle.check_file( path )

   assert result == []


def Test_CheckFile_TestUnsortedImports_ExpectUnsortedViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', False )
   path = _write( tmp_path, FILE_NAME, UNSORTED_SOURCE )

   result = PythonImportStyle.check_file( path )

   assert result == [ _unsorted_violation( path.as_posix() ) ]
   assert path.read_text() == UNSORTED_SOURCE


def Test_CheckFile_TestInlineImport_ExpectInlineViolationOnly(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', False )
   path = _write( tmp_path, FILE_NAME, INLINE_SOURCE )

   result = PythonImportStyle.check_file( path )

   assert result == [ _inline_violation( path.as_posix() ) ]


def Test_CheckFile_TestFixUnsortedImports_ExpectSortedFile(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', True )
   path = _write( tmp_path, FILE_NAME, UNSORTED_SOURCE )

   result = PythonImportStyle.check_file( path )

   assert result == []
   assert path.read_text() == SORTED_SOURCE


def Test_CheckFile_TestFixInlineImport_ExpectHoistedImport(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', True )
   path = _write( tmp_path, FILE_NAME, INLINE_SOURCE )

   result = PythonImportStyle.check_file( path )

   assert result == []
   assert path.read_text() == HOISTED_SOURCE


def Test_CheckFile_TestFixInlineAndUnsortedImports_ExpectHoistedAndSorted(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', True )
   path = _write( tmp_path, FILE_NAME, INLINE_AND_UNSORTED_SOURCE )

   result = PythonImportStyle.check_file( path )

   assert result == []
   assert path.read_text() == FIXED_INLINE_AND_UNSORTED_SOURCE


def Test_Main_TestCleanProject_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   result = PythonImportStyle.main()

   assert result == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestCleanTemporaryProject_ExpectSuccess(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', False )
   _write( tmp_path, FILE_NAME, CLEAN_SOURCE )

   result = PythonImportStyle.main()

   assert result == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestViolations_ExpectFailureAndReport(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', False )
   _write( tmp_path, 'unsorted.py', UNSORTED_SOURCE )
   _write( tmp_path, 'inline.py', INLINE_SOURCE )

   result = PythonImportStyle.main()

   assert result == 1
   assert capsys.readouterr().out.splitlines() == [
      AppStringProvider.format( 'lint.messages.pythonImportHeader' ),
      _inline_violation( 'inline.py' ),
      _unsorted_violation( 'unsorted.py' ),
      '',
      AppStringProvider.format( 'lint.messages.pythonImportFix' ).strip(),
   ]


def Test_Main_TestExcludedPaths_ExpectIgnored(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', False )
   _write( tmp_path, 'pyproject.toml', "[tool.tzg_python_style]\nexclude = [ 'scripts/*.py' ]\n" )
   _write( tmp_path, 'scripts/sample.py', UNSORTED_SOURCE )
   _write( tmp_path, f'{ CACHE_DIRECTORY }/sample.py', UNSORTED_SOURCE )

   result = PythonImportStyle.main()

   assert result == 0


def Test_Main_TestFixEnabled_ExpectFilesFixed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )
   monkeypatch.setattr( PythonImportStyle, 'SHOULD_FIX', True )
   unsorted = _write( tmp_path, 'unsorted.py', UNSORTED_SOURCE )
   inline = _write( tmp_path, 'inline.py', INLINE_SOURCE )

   result = PythonImportStyle.main()

   assert result == 0
   assert unsorted.read_text() == SORTED_SOURCE
   assert inline.read_text() == HOISTED_SOURCE
   assert capsys.readouterr().out == ''
