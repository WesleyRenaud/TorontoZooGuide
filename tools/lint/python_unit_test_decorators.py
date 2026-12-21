from __future__ import annotations

import ast


class PythonUnitTestDecorators():
   @classmethod
   def has_decorator( cls, node: ast.FunctionDef, decorator_name: str ) -> bool:
      for decorator in node.decorator_list:
         if isinstance( decorator, ast.Attribute ) and decorator.attr == decorator_name:
            return True

         if (
               isinstance( decorator, ast.Call )
               and isinstance( decorator.func, ast.Attribute )
               and decorator.func.attr == decorator_name ):
            return True

      return False
