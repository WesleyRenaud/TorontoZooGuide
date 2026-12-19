from __future__ import annotations

from pathlib import Path

import pytest

from tools.lint.python_lint_paths import PythonLintPaths

RELATIVE_FILE = 'api/sample.py'
OUTSIDE_FILE = '/elsewhere/sample.py'
CACHE_DIRECTORY = '__pycache__'
EXCLUDED_PATTERN = 'scripts/*.py'
OTHER_ROOT_FILE = 'pkg/sample.py'


def Test_GetDisplayPath_TestProjectFile_ExpectRelativePath() -> None:
   path = PythonLintPaths.ROOT / RELATIVE_FILE

   result = PythonLintPaths.get_display_path( path, PythonLintPaths.ROOT )

   assert result == RELATIVE_FILE


def Test_GetDisplayPath_TestOutsideFile_ExpectAbsolutePath() -> None:
   path = Path( OUTSIDE_FILE )

   result = PythonLintPaths.get_display_path( path, PythonLintPaths.ROOT )

   assert result == OUTSIDE_FILE


def Test_GetDisplayPath_TestOtherRoot_ExpectPathRelativeToRoot( tmp_path: Path ) -> None:
   path = tmp_path / OTHER_ROOT_FILE

   result = PythonLintPaths.get_display_path( path, tmp_path )

   assert result == OTHER_ROOT_FILE


def Test_HasExcludedDirectory_TestCacheDirectory_ExpectTrue() -> None:
   path = PythonLintPaths.ROOT / 'api' / CACHE_DIRECTORY / 'sample.py'

   result = PythonLintPaths.has_excluded_directory( path )

   assert result == True


def Test_HasExcludedDirectory_TestSourceFile_ExpectFalse() -> None:
   path = PythonLintPaths.ROOT / RELATIVE_FILE

   result = PythonLintPaths.has_excluded_directory( path )

   assert result == False


def Test_MatchesAnyPattern_TestMatchingPattern_ExpectTrue() -> None:
   path = PythonLintPaths.ROOT / 'scripts' / 'sample.py'

   result = PythonLintPaths.matches_any_pattern(
      path,
      [ EXCLUDED_PATTERN ],
      PythonLintPaths.ROOT )

   assert result == True


def Test_MatchesAnyPattern_TestNoPatterns_ExpectFalse() -> None:
   path = PythonLintPaths.ROOT / 'scripts' / 'sample.py'

   result = PythonLintPaths.matches_any_pattern( path, [], PythonLintPaths.ROOT )

   assert result == False


def Test_MatchesAnyPattern_TestOutsideRoot_ExpectValueError( tmp_path: Path ) -> None:
   path = tmp_path / 'sample.py'

   with pytest.raises( ValueError ):
      PythonLintPaths.matches_any_pattern( path, [], PythonLintPaths.ROOT )


def Test_IsExcludedPath_TestCacheDirectory_ExpectTrue() -> None:
   path = PythonLintPaths.ROOT / 'api' / CACHE_DIRECTORY / 'sample.py'

   result = PythonLintPaths.is_excluded_path( path, [], PythonLintPaths.ROOT )

   assert result == True


def Test_IsExcludedPath_TestMatchingPattern_ExpectTrue() -> None:
   path = PythonLintPaths.ROOT / 'scripts' / 'sample.py'

   result = PythonLintPaths.is_excluded_path(
      path,
      [ EXCLUDED_PATTERN ],
      PythonLintPaths.ROOT )

   assert result == True


def Test_IsExcludedPath_TestSourceFile_ExpectFalse() -> None:
   path = PythonLintPaths.ROOT / RELATIVE_FILE

   result = PythonLintPaths.is_excluded_path(
      path,
      [ EXCLUDED_PATTERN ],
      PythonLintPaths.ROOT )

   assert result == False
