from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_homogeneous_collection_style import PythonHomogeneousCollectionStyle
from tools.lint.python_object_annotation_style import PythonObjectAnnotationStyle


class PythonCallableAnnotationStyle():
   @classmethod
   def report_callable_annotations(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      cls.report_argument_annotations( violations, path, node )
      cls.report_vararg_annotation( violations, path, node )
      cls.report_kwarg_annotation( violations, path, node )
      cls.report_return_annotation( violations, path, node )


   @classmethod
   def report_argument_annotations(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      all_arguments = [
         *node.args.posonlyargs,
         *node.args.args,
         *node.args.kwonlyargs,
      ]

      for arg in all_arguments:
         if arg.arg in { 'self', 'cls' }:
            continue

         cls.report_argument_annotation( violations, path, node, arg )


   @classmethod
   def report_argument_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef,
         arg: ast.arg ) -> None:
      if arg.annotation is None:
         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            arg.lineno or node.lineno,
            ( arg.col_offset or 0 ) + 1,
            AppStringProvider.format(
               'lint.messages.missingArgumentType',
               name=arg.arg ) )
         return

      if PythonObjectAnnotationStyle.annotation_uses_disallowed_object( arg.annotation ):
         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            arg.lineno or node.lineno,
            ( arg.col_offset or 0 ) + 1,
            AppStringProvider.format(
               'lint.messages.objectArgumentType',
               name=arg.arg ) )

      PythonHomogeneousCollectionStyle.report_disallowed_homogeneous_collections( violations, path, arg.annotation )


   @classmethod
   def report_variadic_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef,
         argument: ast.arg | None,
         missing_message_key: str ) -> None:
      if argument is None:
         return

      if argument.annotation is not None:
         PythonHomogeneousCollectionStyle.report_disallowed_homogeneous_collections( violations, path, argument.annotation )
         return

      HouseStyleViolationReporter.add_violation(
         violations,
         path,
         argument.lineno or node.lineno,
         ( argument.col_offset or 0 ) + 1,
         AppStringProvider.format(
            missing_message_key,
            name=argument.arg ) )


   @classmethod
   def report_vararg_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      cls.report_variadic_annotation(
         violations,
         path,
         node,
         node.args.vararg,
         'lint.messages.missingVarargType' )


   @classmethod
   def report_kwarg_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      cls.report_variadic_annotation(
         violations,
         path,
         node,
         node.args.kwarg,
         'lint.messages.missingKwargType' )


   @classmethod
   def missing_return_message( cls, name: str ) -> str:
      if name == '__init__':
         return AppStringProvider.format( 'lint.messages.missingInitReturn' )

      return AppStringProvider.format(
         'lint.messages.missingReturnType',
         name=name )


   @classmethod
   def report_return_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      if node.returns is None:
         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            node.lineno,
            1,
            cls.missing_return_message( node.name ) )

         return

      if PythonObjectAnnotationStyle.annotation_uses_disallowed_object( node.returns ):
         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            node.returns.lineno or node.lineno,
            ( node.returns.col_offset or 0 ) + 1,
            AppStringProvider.format(
               'lint.messages.objectReturnType',
               name=node.name ) )

      PythonHomogeneousCollectionStyle.report_disallowed_homogeneous_collections( violations, path, node.returns )
