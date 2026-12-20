from __future__ import annotations

import ast


class PythonModuleImportPreamble():
   @classmethod
   def get_module_docstring_node( cls, tree: ast.Module ) -> ast.Expr | None:
      if not tree.body:
         return None

      first_node = tree.body[ 0 ]

      if (
            isinstance( first_node, ast.Expr )
            and isinstance( first_node.value, ast.Constant )
            and isinstance( first_node.value.value, str ) ):
         return first_node

      return None


   @classmethod
   def get_allowed_import_nodes( cls, tree: ast.Module ) -> list[ ast.Import | ast.ImportFrom ]:
      nodes = list( tree.body )
      docstring_node = cls.get_module_docstring_node( tree )

      if docstring_node is not None:
         nodes = nodes[ 1: ]

      imports: list[ ast.Import | ast.ImportFrom ] = []

      for node in nodes:
         if not isinstance( node, ( ast.Import, ast.ImportFrom ) ):
            break

         imports.append( node )

      return imports


   @classmethod
   def get_import_insert_line( cls, tree: ast.Module ) -> int:
      insert_line = 0

      for node in tree.body:
         if (
               isinstance( node, ast.ImportFrom )
               and node.module == '__future__' ):
            insert_line = node.end_lineno or node.lineno
            continue

         if (
               isinstance( node, ast.Expr )
               and isinstance( node.value, ast.Constant )
               and isinstance( node.value.value, str ) ):
            insert_line = node.end_lineno or node.lineno
            continue

         break

      return insert_line
