from __future__ import annotations

from pathlib import Path

import pytest

from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.python_one_class_file_selection import PythonOneClassFileSelection


def _use_root( tmp_path: Path, monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonOneClassFileSelection, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonLintPaths, 'ROOT', tmp_path )


def _write( root: Path, relative_path: str, source: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( source )
   return path


def _write_catalog( tmp_path: Path, monkeypatch: pytest.MonkeyPatch, source: str ) -> None:
   catalog_path = _write( tmp_path, 'shared/enums/catalog.json', source )
   monkeypatch.setattr( PythonOneClassFileSelection, 'SHARED_ENUMS_CATALOG_PATH', catalog_path )


def Test_LoadSharedEnumPythonModules_TestProjectCatalog_ExpectEnumModules() -> None:
   assert 'api/shared/enums/api_error_type.py' in PythonOneClassFileSelection.load_shared_enum_python_modules()


def Test_LoadSharedEnumPythonModules_TestMissingCatalog_ExpectNoModules(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonOneClassFileSelection, 'SHARED_ENUMS_CATALOG_PATH', tmp_path / 'missing.json' )

   assert PythonOneClassFileSelection.load_shared_enum_python_modules() == set()


def Test_LoadSharedEnumPythonModules_TestCatalogEntries_ExpectStringModulesOnly(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _write_catalog(
      tmp_path,
      monkeypatch,
      '{ "enums": [ { "pythonModule": "api/first.py" }, { "pythonModule": 3 }, { "id": "second" } ] }' )

   assert PythonOneClassFileSelection.load_shared_enum_python_modules() == { 'api/first.py' }


def Test_LoadSharedEnumPythonModules_TestCatalogWithoutEnums_ExpectNoModules(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _write_catalog( tmp_path, monkeypatch, '{ "other": [] }' )

   assert PythonOneClassFileSelection.load_shared_enum_python_modules() == set()


def Test_IsExcludedPath_TestGlobstarPattern_ExpectExcluded() -> None:
   path = PythonOneClassFileSelection.ROOT / 'api' / 'seed' / 'tables' / 'animal_seed_table.py'

   assert PythonOneClassFileSelection.is_excluded_path( path, [ 'api/**/animal_seed_table.py' ] ) == True


def Test_IsExcludedPath_TestWildcardPattern_ExpectExcluded() -> None:
   path = PythonOneClassFileSelection.ROOT / 'api' / 'zoo.py'

   assert PythonOneClassFileSelection.is_excluded_path( path, [ 'api/*.py' ] ) == True


def Test_IsExcludedPath_TestOtherPattern_ExpectNotExcluded() -> None:
   path = PythonOneClassFileSelection.ROOT / 'api' / 'zoo.py'

   assert PythonOneClassFileSelection.is_excluded_path( path, [ 'tools/*.py' ] ) == False


def Test_IterPythonFiles_TestMatchingFiles_ExpectSortedUniquePaths(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )
   second = _write( tmp_path, 'api/b.py', '' )
   first = _write( tmp_path, 'api/a.py', '' )
   _write( tmp_path, 'api/notes.txt', '' )

   assert PythonOneClassFileSelection.iter_python_files( [ 'api/**/*.py', 'api/*.py' ] ) == [ first, second ]


def Test_IsSkippedFile_TestPackageFiles_ExpectSkipped() -> None:
   assert PythonOneClassFileSelection.is_skipped_file( Path( 'api/__init__.py' ) ) == True
   assert PythonOneClassFileSelection.is_skipped_file( Path( 'api/__main__.py' ) ) == True


def Test_IsSkippedFile_TestModuleFile_ExpectNotSkipped() -> None:
   assert PythonOneClassFileSelection.is_skipped_file( Path( 'api/zoo.py' ) ) == False


def Test_SkipsClassCheck_TestSharedEnumModule_ExpectSkipped() -> None:
   path = PythonOneClassFileSelection.ROOT / 'api' / 'shared' / 'enums' / 'api_error_type.py'

   assert PythonOneClassFileSelection.skips_class_check(
      path,
      [],
      { 'api/shared/enums/api_error_type.py' } ) == True


def Test_SkipsClassCheck_TestExcludedPath_ExpectSkipped() -> None:
   path = PythonOneClassFileSelection.ROOT / 'api' / 'zoo.py'

   assert PythonOneClassFileSelection.skips_class_check( path, [ 'api/zoo.py' ], set() ) == True


def Test_SkipsClassCheck_TestRegularModule_ExpectNotSkipped() -> None:
   path = PythonOneClassFileSelection.ROOT / 'api' / 'zoo.py'

   assert PythonOneClassFileSelection.skips_class_check( path, [ 'tools/*.py' ], set() ) == False
