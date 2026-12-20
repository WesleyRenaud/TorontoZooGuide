from __future__ import annotations

from pathlib import Path

import pytest

from tools.lint.python_namespace_holder_modules import PythonNamespaceHolderModules


def _write( root: Path, relative_path: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( '' )
   return path


def Test_NamespaceHolderClassName_TestHolderStem_ExpectPascalCaseName() -> None:
   assert PythonNamespaceHolderModules.namespace_holder_class_name( Path( 'api/paths.py' ) ) == 'Paths'
   assert PythonNamespaceHolderModules.namespace_holder_class_name( Path( 'api/constants.py' ) ) == 'Constants'


def Test_NamespaceHolderClassName_TestRoutesStem_ExpectPascalCaseName() -> None:
   assert PythonNamespaceHolderModules.namespace_holder_class_name( Path( 'api/animal_routes.py' ) ) == 'AnimalRoutes'


def Test_NamespaceHolderClassName_TestOtherStem_ExpectNone() -> None:
   assert PythonNamespaceHolderModules.namespace_holder_class_name( Path( 'api/zoo.py' ) ) == None


def Test_BuildNamespaceHolderModules_TestProjectFiles_ExpectHolderModules() -> None:
   modules = PythonNamespaceHolderModules.build_namespace_holder_modules( [ 'api/**/*.py' ] )

   assert modules[ 'paths' ] == 'Paths'
   assert 'zoo' not in modules


def Test_BuildNamespaceHolderModules_TestTemporaryRoot_ExpectHoldersFromIncludedFiles(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonNamespaceHolderModules, 'ROOT', tmp_path )
   _write( tmp_path, 'api/types.py' )
   _write( tmp_path, 'api/zoo_hours_routes.py' )
   _write( tmp_path, 'api/zoo.py' )
   _write( tmp_path, 'tools/data.py' )

   assert PythonNamespaceHolderModules.build_namespace_holder_modules( [ 'api/**/*.py' ] ) == {
      'types': 'Types',
      'zoo_hours_routes': 'ZooHoursRoutes',
   }


def Test_BuildNamespaceHolderModules_TestNoIncludedFiles_ExpectNoModules(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonNamespaceHolderModules, 'ROOT', tmp_path )

   assert PythonNamespaceHolderModules.build_namespace_holder_modules( [ 'api/**/*.py' ] ) == {}
