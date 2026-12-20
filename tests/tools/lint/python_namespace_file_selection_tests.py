from __future__ import annotations

from pathlib import Path

import pytest

from tools.lint.python_namespace_file_selection import PythonNamespaceFileSelection


def Test_GetDisplayPath_TestProjectFile_ExpectRelativePath() -> None:
   path = PythonNamespaceFileSelection.ROOT / 'api' / 'zoo.py'

   assert PythonNamespaceFileSelection.get_display_path( path ) == 'api/zoo.py'


def Test_GetDisplayPath_TestTemporaryRoot_ExpectPathRelativeToRoot(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonNamespaceFileSelection, 'ROOT', tmp_path )

   assert PythonNamespaceFileSelection.get_display_path( tmp_path / 'api' / 'paths.py' ) == 'api/paths.py'


def Test_GetDisplayPath_TestFileOutsideRoot_ExpectAbsolutePath() -> None:
   assert PythonNamespaceFileSelection.get_display_path( Path( '/elsewhere/sample.py' ) ) == '/elsewhere/sample.py'


def Test_IsExcludedPath_TestGlobstarPattern_ExpectExcluded() -> None:
   path = PythonNamespaceFileSelection.ROOT / 'api' / 'seed' / 'tables' / 'animal_seed_table.py'

   assert PythonNamespaceFileSelection.is_excluded_path( path, [ 'api/**/animal_seed_table.py' ] ) == True


def Test_IsExcludedPath_TestWildcardPattern_ExpectExcluded() -> None:
   path = PythonNamespaceFileSelection.ROOT / 'api' / 'zoo.py'

   assert PythonNamespaceFileSelection.is_excluded_path( path, [ 'tools/*.py', 'api/*.py' ] ) == True


def Test_IsExcludedPath_TestOtherPattern_ExpectNotExcluded() -> None:
   path = PythonNamespaceFileSelection.ROOT / 'api' / 'zoo.py'

   assert PythonNamespaceFileSelection.is_excluded_path( path, [ 'tools/*.py' ] ) == False


def Test_IsExcludedPath_TestNoPatterns_ExpectNotExcluded() -> None:
   path = PythonNamespaceFileSelection.ROOT / 'api' / 'zoo.py'

   assert PythonNamespaceFileSelection.is_excluded_path( path, [] ) == False
