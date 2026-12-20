from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_callable_return_annotation_style import PythonCallableReturnAnnotationStyle


FILE_NAME = 'sample.py'


def _function( source: str ) -> ast.FunctionDef:
   for node in ast.walk( ast.parse( source ) ):
      if isinstance( node, ast.FunctionDef ):
         return node

   raise AssertionError( source )


def _report( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   violations: list[ HouseStyleViolation ] = []
   PythonCallableReturnAnnotationStyle.report_return_annotation(
      violations,
      tmp_path / FILE_NAME,
      _function( source ) )
   return violations


def _messages( violations: list[ HouseStyleViolation ] ) -> list[ str ]:
   return [ violation.message for violation in violations ]


def Test_ReportReturnAnnotation_TestInitWithoutReturn_ExpectMissingInitReturn( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'class A():\n   def __init__( self ):\n      pass\n' ) ) == [
      AppStringProvider.format( 'lint.messages.missingInitReturn' ),
   ]


def Test_ReportReturnAnnotation_TestObjectReturn_ExpectObjectViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f() -> object:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.objectReturnType',
         name='f' ),
   ]


def Test_ReportReturnAnnotation_TestCollectionReturn_ExpectCollectionViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f() -> Iterable[ int ]:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Iterable' ),
   ]


def Test_MissingReturnMessage_TestInit_ExpectInitMessage() -> None:
   assert PythonCallableReturnAnnotationStyle.missing_return_message( '__init__' ) == AppStringProvider.format(
      'lint.messages.missingInitReturn' )


def Test_MissingReturnMessage_TestFunction_ExpectReturnMessage() -> None:
   assert PythonCallableReturnAnnotationStyle.missing_return_message( 'f' ) == AppStringProvider.format(
      'lint.messages.missingReturnType',
      name='f' )


def Test_ReportReturnAnnotation_TestTypedReturn_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _report( tmp_path, 'def f() -> list[ int ]:\n   return []\n' ) == []
