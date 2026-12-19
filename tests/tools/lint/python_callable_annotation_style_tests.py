from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_callable_annotation_style import PythonCallableAnnotationStyle

FILE_NAME = 'sample.py'


def _function( source: str ) -> ast.FunctionDef:
   for node in ast.walk( ast.parse( source ) ):
      if isinstance( node, ast.FunctionDef ):
         return node

   raise AssertionError( source )


def _report( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   violations: list[ HouseStyleViolation ] = []
   PythonCallableAnnotationStyle.report_callable_annotations(
      violations,
      tmp_path / FILE_NAME,
      _function( source ) )
   return violations


def _messages( violations: list[ HouseStyleViolation ] ) -> list[ str ]:
   return [ violation.message for violation in violations ]


def Test_ReportCallableAnnotations_TestFullyTyped_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _report( tmp_path, 'def f( a: int, *args: int, **kwargs: str ) -> list[ int ]:\n   return args\n' ) == []


def Test_ReportCallableAnnotations_TestUntypedFunction_ExpectMissingTypes( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( a ):\n   return a\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.missingArgumentType',
         name='a' ),
      AppStringProvider.format(
         'lint.messages.missingReturnType',
         name='f' ),
   ]


def Test_ReportCallableAnnotations_TestUntypedSelfAndCls_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _report( tmp_path, 'def f( self, cls ) -> None:\n   pass\n' ) == []


def Test_ReportCallableAnnotations_TestUntypedVariadicArguments_ExpectMissingTypes( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( *args, **kwargs ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.missingVarargType',
         name='args' ),
      AppStringProvider.format(
         'lint.messages.missingKwargType',
         name='kwargs' ),
   ]


def Test_ReportCallableAnnotations_TestTypedVariadicCollections_ExpectCollectionViolations( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( *args: Sequence[ int ], **kwargs: Iterable[ str ] ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Sequence' ),
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Iterable' ),
   ]


def Test_ReportCallableAnnotations_TestObjectArgument_ExpectObjectViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( a: object ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.objectArgumentType',
         name='a' ),
   ]


def Test_ReportCallableAnnotations_TestCollectionArgument_ExpectCollectionViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( a: Sequence[ int ] ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Sequence' ),
   ]


def Test_ReportCallableAnnotations_TestInitWithoutReturn_ExpectMissingInitReturn( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'class A():\n   def __init__( self ):\n      pass\n' ) ) == [
      AppStringProvider.format( 'lint.messages.missingInitReturn' ),
   ]


def Test_ReportCallableAnnotations_TestObjectReturn_ExpectObjectViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f() -> object:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.objectReturnType',
         name='f' ),
   ]


def Test_ReportCallableAnnotations_TestCollectionReturn_ExpectCollectionViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f() -> Iterable[ int ]:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Iterable' ),
   ]


def Test_ReportCallableAnnotations_TestPositionalOnlyUntyped_ExpectMissingArgumentType( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( a, /, b: int ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.missingArgumentType',
         name='a' ),
   ]


def Test_ReportCallableAnnotations_TestKeywordOnlyUntyped_ExpectMissingArgumentType( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( *, b ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.missingArgumentType',
         name='b' ),
   ]


def Test_MissingReturnMessage_TestInit_ExpectInitMessage() -> None:
   assert PythonCallableAnnotationStyle.missing_return_message( '__init__' ) == AppStringProvider.format(
      'lint.messages.missingInitReturn' )


def Test_MissingReturnMessage_TestFunction_ExpectReturnMessage() -> None:
   assert PythonCallableAnnotationStyle.missing_return_message( 'f' ) == AppStringProvider.format(
      'lint.messages.missingReturnType',
      name='f' )
