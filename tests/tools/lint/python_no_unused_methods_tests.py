from __future__ import annotations

import ast
from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.class_parents import ClassParents
from tools.lint.method_definition import MethodDefinition
from tools.lint.python_no_unused_methods import PythonNoUnusedMethods
from tools.lint.python_unused_method_file_selection import PythonUnusedMethodFileSelection


def _write( root: Path, relative_path: str, source: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( source )
   return path


def _unused_message( path: str, line: int, owner: str, name: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.unusedMethod',
      path=path,
      line=line,
      owner=owner,
      name=name )


def Test_CollectReferences_TestTrees_ExpectMethodReferences() -> None:
   trees = {
      Path( 'api/zoo.py' ): ast.parse( 'class Zoo():\n   def open( self ) -> None:\n      pass\n\n\nZoo.open\nzoo.close()\n' ),
   }

   references = PythonNoUnusedMethods.collect_references( trees, [ ClassParents( 'Zoo', [] ) ] )

   assert references.qualified == { 'Zoo': { 'open' } }
   assert 'close' in references.unqualified


def Test_UnusedMethodMessage_TestMethod_ExpectUnusedMethodMessage() -> None:
   method = MethodDefinition( PythonUnusedMethodFileSelection.ROOT / 'api' / 'zoo.py', 4, 'Zoo', 'open' )

   assert PythonNoUnusedMethods.unused_method_message( method ) == _unused_message( 'api/zoo.py', 4, 'Zoo', 'open' )


def Test_CollectViolations_TestUnusedAndUsedMethods_ExpectUnusedViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonUnusedMethodFileSelection, 'ROOT', tmp_path )
   _write( tmp_path, 'api/zoo.py', 'class Zoo():\n   def open( self ) -> None:\n      pass\n\n   def close( self ) -> None:\n      pass\n\n\nZoo().open()\n' )
   _write( tmp_path, 'tests/zoo_tests.py', 'class Zoo():\n   def close( self ) -> None:\n      pass\n\n\nZoo().close()\n' )

   assert PythonNoUnusedMethods.collect_violations() == [ _unused_message( 'api/zoo.py', 5, 'Zoo', 'close' ) ]


def Test_CollectViolations_TestAllMethodsUsed_ExpectNoViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonUnusedMethodFileSelection, 'ROOT', tmp_path )
   _write( tmp_path, 'api/zoo.py', 'class Zoo():\n   def open( self ) -> None:\n      pass\n\n\nZoo().open()\n' )

   assert PythonNoUnusedMethods.collect_violations() == []


def Test_ReportViolations_TestNoViolations_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNoUnusedMethods.report_violations( [] ) == 0
   assert capsys.readouterr().out == ''


def Test_ReportViolations_TestViolations_ExpectFailureAndReport(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNoUnusedMethods.report_violations( [ 'first', 'second' ] ) == 1
   assert capsys.readouterr().out.splitlines() == [
      'first',
      'second',
      '',
      AppStringProvider.format(
         'lint.messages.foundUnusedMethods',
         count=2 ).strip(),
   ]


def Test_Main_TestProject_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNoUnusedMethods.main() == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestTemporaryProjectWithUnusedMethod_ExpectFailureAndReport(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   monkeypatch.setattr( PythonUnusedMethodFileSelection, 'ROOT', tmp_path )
   _write( tmp_path, 'api/zoo.py', 'class Zoo():\n   def forgotten( self ) -> None:\n      pass\n' )

   assert PythonNoUnusedMethods.main() == 1
   assert capsys.readouterr().out.splitlines() == [
      _unused_message( 'api/zoo.py', 2, 'Zoo', 'forgotten' ),
      '',
      AppStringProvider.format(
         'lint.messages.foundUnusedMethods',
         count=1 ).strip(),
   ]
