from __future__ import annotations

import ast
from collections import deque
from pathlib import Path

from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_callable_annotation_style import PythonCallableAnnotationStyle
from tools.lint.python_homogeneous_collection_style import PythonHomogeneousCollectionStyle
from tools.lint.python_tuple_annotation_style import PythonTupleAnnotationStyle


class PythonTypeAnnotationStyle():
   @classmethod
   def check_file(
         cls,
         path: Path,
         tree: ast.AST ) -> list[ HouseStyleViolation ]:
      import_violations: list[ HouseStyleViolation ] = []
      tuple_violations: list[ HouseStyleViolation ] = []
      annotation_violations: list[ HouseStyleViolation ] = []
      parents: dict[ ast.AST, ast.AST ] = {}
      pending: deque[ ast.AST ] = deque( [ tree ] )

      while pending:
         node = pending.popleft()

         if isinstance( node, ( ast.Import, ast.ImportFrom ) ):
            PythonHomogeneousCollectionStyle.report_disallowed_collection_import( import_violations, path, node )
         elif isinstance( node, ast.AnnAssign ):
            PythonHomogeneousCollectionStyle.report_disallowed_homogeneous_collections(
               annotation_violations,
               path,
               node.annotation )
         elif isinstance( node, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
            PythonCallableAnnotationStyle.report_callable_annotations( annotation_violations, path, node )

         if isinstance( node, ast.expr ) and PythonTupleAnnotationStyle.is_tuple_annotation( node ):
            PythonTupleAnnotationStyle.report_tuple_type( tuple_violations, path, node, parents )

         for child in ast.iter_child_nodes( node ):
            parents[ child ] = node
            pending.append( child )

      return [
         *import_violations,
         *tuple_violations,
         *annotation_violations,
      ]
