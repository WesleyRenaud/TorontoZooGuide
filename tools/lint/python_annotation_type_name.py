from __future__ import annotations

import ast


class PythonAnnotationTypeName():
   @classmethod
   def get_name( cls, node: ast.expr ) -> str | None:
      if isinstance( node, ast.Name ):
         return node.id

      if isinstance( node, ast.Attribute ):
         return node.attr

      return None
