from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.shared.text_values import TextValues
from tools.lint.python_import_order_style import PythonImportOrderStyle
from tools.lint.python_lint_paths import PythonLintPaths


class PythonInlineImportStyle():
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
   def find_inline_import_violations(
         cls,
         path: Path,
         tree: ast.Module ) -> list[ str ]:
      allowed = {
         id( node )
         for node in cls.get_allowed_import_nodes( tree )
      }
      violations: list[ str ] = []

      for node in ast.walk( tree ):
         if not isinstance( node, ( ast.Import, ast.ImportFrom ) ):
            continue

         if id( node ) in allowed:
            continue

         display_path = PythonLintPaths.get_display_path( path, PythonLintPaths.ROOT )
         violations.append( AppStringProvider.format(
            'lint.messages.inlineImport',
            path=display_path,
            line=node.lineno ) )

      return violations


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


   @classmethod
   def hoist_inline_imports( cls, path: Path ) -> bool:
      file_text = path.read_text()

      try:
         tree = ast.parse( file_text )
      except SyntaxError:
         return False

      allowed = {
         id( node )
         for node in cls.get_allowed_import_nodes( tree )
      }
      all_import_nodes: list[ ast.Import | ast.ImportFrom ] = []

      for node in ast.walk( tree ):
         if not isinstance( node, ( ast.Import, ast.ImportFrom ) ):
            continue

         all_import_nodes.append( node )

      inline_imports = [
         node
         for node in all_import_nodes
         if id( node ) not in allowed
      ]

      if not inline_imports:
         return False

      unique_imports: list[ ast.Import | ast.ImportFrom ] = []
      seen_text: set[ str ] = set()

      for node in all_import_nodes:
         text = PythonImportOrderStyle.format_import_node( node )

         if text in seen_text:
            continue

         seen_text.add( text )
         unique_imports.append( node )

      import_line_numbers: set[ int ] = set()

      for node in all_import_nodes:
         end_line = node.end_lineno or node.lineno

         import_line_numbers.update( range( node.lineno, end_line + 1 ) )

      lines = file_text.splitlines()
      kept_lines = [
         line
         for line_number, line in enumerate( lines, start=1 )
         if line_number not in import_line_numbers
      ]
      insert_line = cls.get_import_insert_line( tree )
      kept_insert_index = sum(
         1
         for line_number in range( 1, insert_line + 1 )
         if line_number not in import_line_numbers )
      import_block = PythonImportOrderStyle.build_expected_import_block( unique_imports ).splitlines()
      updated_lines = [
         *kept_lines[ :kept_insert_index ],
         *import_block,
         *kept_lines[ kept_insert_index: ],
      ]

      while (
            kept_insert_index < len( updated_lines )
            and updated_lines[ kept_insert_index ] == ''
            and kept_insert_index > 0
            and updated_lines[ kept_insert_index - 1 ] == '' ):
         del updated_lines[ kept_insert_index ]

      path.write_text(
         TextValues.join_lines( updated_lines )
         + ( '\n' if file_text.endswith( '\n' ) else '' ) )

      return True


   @classmethod
   def get_import_preamble_nodes( cls, tree: ast.Module ) -> list[ ast.Import | ast.ImportFrom ]:
      return cls.get_allowed_import_nodes( tree )
