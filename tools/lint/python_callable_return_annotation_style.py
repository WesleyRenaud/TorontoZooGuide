from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_homogeneous_collection_style import PythonHomogeneousCollectionStyle
from tools.lint.python_object_annotation_style import PythonObjectAnnotationStyle


class PythonCallableReturnAnnotationStyle():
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
