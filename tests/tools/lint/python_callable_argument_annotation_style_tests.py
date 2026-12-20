from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_callable_argument_annotation_style import PythonCallableArgumentAnnotationStyle


FILE_NAME = 'sample.py'


def _function( source: str ) -> ast.FunctionDef:
   for node in ast.walk( ast.parse( source ) ):
      if isinstance( node, ast.FunctionDef ):
         return node

   raise AssertionError( source )


def _report( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   violations: list[ HouseStyleViolation ] = []
   PythonCallableArgumentAnnotationStyle.report_argument_annotations(
      violations,
      tmp_path / FILE_NAME,
      _function( source ) )
   return violations


def _messages( violations: list[ HouseStyleViolation ] ) -> list[ str ]:
   return [ violation.message for violation in violations ]


def Test_ReportArgumentAnnotations_TestUntypedSelfAndCls_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _report( tmp_path, 'def f( self, cls ) -> None:\n   pass\n' ) == []


def Test_ReportArgumentAnnotations_TestObjectArgument_ExpectObjectViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( a: object ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.objectArgumentType',
         name='a' ),
   ]


def Test_ReportArgumentAnnotations_TestCollectionArgument_ExpectCollectionViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( a: Sequence[ int ] ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Sequence' ),
   ]


def Test_ReportArgumentAnnotations_TestPositionalOnlyUntyped_ExpectMissingArgumentType( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( a, /, b: int ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.missingArgumentType',
         name='a' ),
   ]


def Test_ReportArgumentAnnotations_TestKeywordOnlyUntyped_ExpectMissingArgumentType( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( *, b ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.missingArgumentType',
         name='b' ),
   ]


def Test_ReportArgumentAnnotation_TestUntypedSelf_ExpectMissingArgumentType( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []
   node = _function( 'def f( self ) -> None:\n   pass\n' )
   PythonCallableArgumentAnnotationStyle.report_argument_annotation(
      violations,
      tmp_path / FILE_NAME,
      node,
      node.args.args[ 0 ] )

   assert _messages( violations ) == [
      AppStringProvider.format(
         'lint.messages.missingArgumentType',
         name='self' ),
   ]


def Test_ReportArgumentAnnotations_TestTypedArguments_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _report( tmp_path, 'def f( a: int, *, b: str ) -> None:\n   pass\n' ) == []
