from __future__ import annotations

from pathlib import Path

import pytest

from tools.lint.python_unused_method_file_selection import PythonUnusedMethodFileSelection


def _write( root: Path, relative_path: str, source: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( source )
   return path


def Test_IterProductionFiles_TestProjectFiles_ExpectProductionFilesOnly(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonUnusedMethodFileSelection, 'ROOT', tmp_path )
   _write( tmp_path, 'api/zoo.py', '' )
   _write( tmp_path, 'api/animals/animal.py', '' )
   _write( tmp_path, 'tests/api/zoo_tests.py', '' )
   _write( tmp_path, 'api/__pycache__/zoo.py', '' )
   _write( tmp_path, '.venv/lib/site.py', '' )
   _write( tmp_path, 'api/readme.txt', '' )

   assert PythonUnusedMethodFileSelection.iter_production_files() == [
      tmp_path / 'api' / 'animals' / 'animal.py',
      tmp_path / 'api' / 'zoo.py',
   ]


def Test_IterProductionFiles_TestNoFiles_ExpectNoFiles(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonUnusedMethodFileSelection, 'ROOT', tmp_path )

   assert PythonUnusedMethodFileSelection.iter_production_files() == []


def Test_ParseProductionTrees_TestProjectFiles_ExpectParsedTrees(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonUnusedMethodFileSelection, 'ROOT', tmp_path )
   zoo = _write( tmp_path, 'api/zoo.py', 'class Zoo():\n   pass\n' )
   _write( tmp_path, 'tests/zoo_tests.py', 'x = 1\n' )

   trees = PythonUnusedMethodFileSelection.parse_production_trees()

   assert list( trees ) == [ zoo ]
   assert [ node.name for node in trees[ zoo ].body ] == [ 'Zoo' ]
