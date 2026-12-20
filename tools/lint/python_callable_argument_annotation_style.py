from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_homogeneous_collection_style import PythonHomogeneousCollectionStyle
from tools.lint.python_object_annotation_style import PythonObjectAnnotationStyle


class PythonCallableArgumentAnnotationStyle():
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
