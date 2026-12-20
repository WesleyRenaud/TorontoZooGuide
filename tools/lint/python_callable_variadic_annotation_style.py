from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_homogeneous_collection_style import PythonHomogeneousCollectionStyle


class PythonCallableVariadicAnnotationStyle():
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
