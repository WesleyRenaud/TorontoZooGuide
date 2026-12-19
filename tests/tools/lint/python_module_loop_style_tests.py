from __future__ import annotations

import ast
from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.python_module_loop_style import PythonModuleLoopStyle


def _write( tmp_path: Path, monkeypatch: pytest.MonkeyPatch, source: str ) -> Path:
   monkeypatch.setattr( PythonLintPaths, 'ROOT', tmp_path )
   path = tmp_path / 'sample.py'
   path.write_text( source )
   return path


def _loop_message( line: int ) -> str:
   return AppStringProvider.format(
      'lint.messages.moduleForLoop',
      path='sample.py',
      line=line )


def _name_message( line: int, name: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.nameInsideClass',
      path='sample.py',
      line=line,
      name=name )


def Test_AssignedNames_TestAssignToNames_ExpectNames() -> None:
   node = ast.parse( 'first = second = 1\n' ).body[ 0 ]

   assert PythonModuleLoopStyle.assigned_names( node ) == [ 'first', 'second' ]


def Test_AssignedNames_TestAssignToSubscript_ExpectNoNames() -> None:
   node = ast.parse( 'values[ 0 ] = 1\n' ).body[ 0 ]

   assert PythonModuleLoopStyle.assigned_names( node ) == []


def Test_AssignedNames_TestAnnotatedAssign_ExpectName() -> None:
   node = ast.parse( 'count: int = 1\n' ).body[ 0 ]

   assert PythonModuleLoopStyle.assigned_names( node ) == [ 'count' ]


def Test_AssignedNames_TestAnnotatedAttribute_ExpectNoNames() -> None:
   node = ast.parse( 'owner.count: int = 1\n' ).body[ 0 ]

   assert PythonModuleLoopStyle.assigned_names( node ) == []


def Test_AssignedNames_TestOtherStatement_ExpectNoNames() -> None:
   node = ast.parse( 'print( 1 )\n' ).body[ 0 ]

   assert PythonModuleLoopStyle.assigned_names( node ) == []


def Test_NamesLoadedIn_TestLoop_ExpectLoadedNamesOnly() -> None:
   node = ast.parse( 'for item in items:\n   item = other\n' ).body[ 0 ]

   assert PythonModuleLoopStyle.names_loaded_in( node ) == { 'items', 'other' }


def Test_ModuleLoops_TestMixedStatements_ExpectTopLevelLoopsOnly() -> None:
   tree = ast.parse( 'for a in b:\n   pass\nx = 1\nclass C:\n   for c in d:\n      pass\nfor e in f:\n   pass\n' )
   loops = PythonModuleLoopStyle.module_loops( tree )

   assert [ loop.lineno for loop in loops ] == [ 1, 7 ]


def Test_NamesUsedByLoops_TestTwoLoops_ExpectCombinedNames() -> None:
   loops = PythonModuleLoopStyle.module_loops( ast.parse( 'for a in first:\n   pass\nfor b in second:\n   print( third )\n' ) )

   assert PythonModuleLoopStyle.names_used_by_loops( loops ) == { 'first', 'print', 'second', 'third' }


def Test_LoopViolation_TestLoop_ExpectMessage() -> None:
   loop = PythonModuleLoopStyle.module_loops( ast.parse( '\nfor a in b:\n   pass\n' ) )[ 0 ]

   assert PythonModuleLoopStyle.loop_violation( 'sample.py', loop ) == _loop_message( 2 )


def Test_AssignedNameViolations_TestUsedAndUnusedNames_ExpectUsedNameOnly() -> None:
   node = ast.parse( 'used = unused = 1\n' ).body[ 0 ]

   assert PythonModuleLoopStyle.assigned_name_violations( 'sample.py', node, { 'used' } ) == [
      _name_message( 1, 'used' ),
   ]


def Test_ViolationsInTree_TestNoLoops_ExpectNoViolations() -> None:
   tree = ast.parse( 'count = 1\n\n\nclass Sample:\n   pass\n' )

   assert PythonModuleLoopStyle.violations_in_tree( 'sample.py', tree ) == []


def Test_ViolationsInTree_TestLoopUsingModuleName_ExpectLoopAndNameViolations() -> None:
   tree = ast.parse( 'values = [ 1 ]\nother = 2\n\nfor value in values:\n   print( value )\n' )

   assert PythonModuleLoopStyle.violations_in_tree( 'sample.py', tree ) == [
      _name_message( 1, 'values' ),
      _loop_message( 4 ),
   ]


def Test_OutsideClassViolations_TestAnnotatedNameUsedByLoop_ExpectViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'values: list[ int ] = [ 1 ]\n\nfor value in values:\n   pass\n' )

   assert PythonModuleLoopStyle.outside_class_violations( path ) == [
      _name_message( 1, 'values' ),
      _loop_message( 3 ),
   ]


def Test_OutsideClassViolations_TestLoopInsideClass_ExpectNoViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'class Sample:\n   for value in [ 1 ]:\n      pass\n' )

   assert PythonModuleLoopStyle.outside_class_violations( path ) == []


def Test_OutsideClassViolations_TestSyntaxError_ExpectSyntaxError(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'def broken( -> None:\n' )

   violations = PythonModuleLoopStyle.outside_class_violations( path )

   assert len( violations ) == 1
   assert violations[ 0 ].startswith( 'sample.py: ' )
