from __future__ import annotations

import ast
from pathlib import Path

from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_callable_argument_annotation_style import PythonCallableArgumentAnnotationStyle
from tools.lint.python_callable_return_annotation_style import PythonCallableReturnAnnotationStyle
from tools.lint.python_callable_variadic_annotation_style import PythonCallableVariadicAnnotationStyle


class PythonCallableAnnotationStyle():
   @classmethod
   def report_callable_annotations(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      PythonCallableArgumentAnnotationStyle.report_argument_annotations( violations, path, node )
      PythonCallableVariadicAnnotationStyle.report_variadic_annotation(
         violations,
         path,
         node,
         node.args.vararg,
         'lint.messages.missingVarargType' )
      PythonCallableVariadicAnnotationStyle.report_variadic_annotation(
         violations,
         path,
         node,
         node.args.kwarg,
         'lint.messages.missingKwargType' )
      PythonCallableReturnAnnotationStyle.report_return_annotation( violations, path, node )
