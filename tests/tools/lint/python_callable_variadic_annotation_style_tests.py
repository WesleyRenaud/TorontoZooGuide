from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_callable_variadic_annotation_style import PythonCallableVariadicAnnotationStyle


FILE_NAME = 'sample.py'


def _function( source: str ) -> ast.FunctionDef:
   for node in ast.walk( ast.parse( source ) ):
      if isinstance( node, ast.FunctionDef ):
         return node

   raise AssertionError( source )


def _report( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   violations: list[ HouseStyleViolation ] = []
   node = _function( source )
   PythonCallableVariadicAnnotationStyle.report_variadic_annotation(
      violations,
      tmp_path / FILE_NAME,
      node,
      node.args.vararg,
      'lint.messages.missingVarargType' )
   PythonCallableVariadicAnnotationStyle.report_variadic_annotation(
      violations,
      tmp_path / FILE_NAME,
      node,
      node.args.kwarg,
      'lint.messages.missingKwargType' )
   return violations


def _messages( violations: list[ HouseStyleViolation ] ) -> list[ str ]:
   return [ violation.message for violation in violations ]


def Test_ReportVariadicAnnotation_TestUntypedVariadicArguments_ExpectMissingTypes( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( *args, **kwargs ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.missingVarargType',
         name='args' ),
      AppStringProvider.format(
         'lint.messages.missingKwargType',
         name='kwargs' ),
   ]


def Test_ReportVariadicAnnotation_TestTypedVariadicCollections_ExpectCollectionViolations( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'def f( *args: Sequence[ int ], **kwargs: Iterable[ str ] ) -> None:\n   pass\n' ) ) == [
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Sequence' ),
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Iterable' ),
   ]


def Test_ReportVariadicAnnotation_TestNoVariadicArguments_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _report( tmp_path, 'def f( a: int ) -> None:\n   pass\n' ) == []


def Test_ReportVariadicAnnotation_TestTypedVariadicArguments_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _report( tmp_path, 'def f( *args: tuple[ int, ... ], **kwargs: dict[ str, int ] ) -> None:\n   pass\n' ) == []
