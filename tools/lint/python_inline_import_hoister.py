from __future__ import annotations

import ast
from pathlib import Path

from api.shared.text_values import TextValues
from tools.lint.python_import_order_style import PythonImportOrderStyle
from tools.lint.python_module_import_preamble import PythonModuleImportPreamble


class PythonInlineImportHoister():
   @classmethod
   def _parse_source( cls, file_text: str ) -> ast.Module | None:
      try:
         return ast.parse( file_text )
      except SyntaxError:
         return None


   @classmethod
   def _collect_import_nodes( cls, tree: ast.AST ) -> list[ ast.Import | ast.ImportFrom ]:
      return [
         node
         for node in ast.walk( tree )
         if isinstance( node, ( ast.Import, ast.ImportFrom ) )
      ]


   @classmethod
   def _has_inline_imports(
         cls,
         tree: ast.Module,
         import_nodes: list[ ast.Import | ast.ImportFrom ] ) -> bool:
      allowed = {
         id( node )
         for node in PythonModuleImportPreamble.get_allowed_import_nodes( tree )
      }

      return any( id( node ) not in allowed for node in import_nodes )


   @classmethod
   def _deduplicate_imports(
         cls,
         import_nodes: list[ ast.Import | ast.ImportFrom ] ) -> list[ ast.Import | ast.ImportFrom ]:
      unique_imports: list[ ast.Import | ast.ImportFrom ] = []
      seen_text: set[ str ] = set()

      for node in import_nodes:
         text = PythonImportOrderStyle.format_import_node( node )

         if text in seen_text:
            continue

         seen_text.add( text )
         unique_imports.append( node )

      return unique_imports


   @classmethod
   def _collect_import_line_numbers(
         cls,
         import_nodes: list[ ast.Import | ast.ImportFrom ] ) -> set[ int ]:
      import_line_numbers: set[ int ] = set()

      for node in import_nodes:
         end_line = node.end_lineno or node.lineno

         import_line_numbers.update( range( node.lineno, end_line + 1 ) )

      return import_line_numbers


   @classmethod
   def _build_updated_lines(
         cls,
         lines: list[ str ],
         import_line_numbers: set[ int ],
         insert_line: int,
         unique_imports: list[ ast.Import | ast.ImportFrom ] ) -> list[ str ]:
      kept_lines = [
         line
         for line_number, line in enumerate( lines, start=1 )
         if line_number not in import_line_numbers
      ]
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

      return updated_lines


   @classmethod
   def hoist_inline_imports( cls, path: Path ) -> bool:
      file_text = path.read_text()
      tree = cls._parse_source( file_text )

      if tree is None:
         return False

      import_nodes = cls._collect_import_nodes( tree )

      if not cls._has_inline_imports( tree, import_nodes ):
         return False

      updated_lines = cls._build_updated_lines(
         file_text.splitlines(),
         cls._collect_import_line_numbers( import_nodes ),
         PythonModuleImportPreamble.get_import_insert_line( tree ),
         cls._deduplicate_imports( import_nodes ) )
      path.write_text(
         TextValues.join_lines( updated_lines )
         + ( '\n' if file_text.endswith( '\n' ) else '' ) )
      return True
