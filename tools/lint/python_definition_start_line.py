from __future__ import annotations

import ast


class PythonDefinitionStartLine():
   @classmethod
   def get_start_line( cls, node: ast.stmt ) -> int:
      decorator_list = getattr( node, 'decorator_list', [] )

      if not decorator_list:
         return node.lineno

      return min( decorator.lineno for decorator in decorator_list )
