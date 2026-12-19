from __future__ import annotations

import ast
import sys

from api.shared.text_values import TextValues
from tools.lint.import_block_line_range import ImportBlockLineRange
from tools.lint.import_declaration import ImportDeclaration
from tools.lint.import_sort_key import ImportSortKey


class PythonImportOrderStyle():
   PROJECT_IMPORT_ROOTS = {
      'api',
      'conftest',
      'tests',
      'tools',
   }


   @classmethod
   def format_alias( cls, alias: ast.alias ) -> str:
      if alias.asname:
         return f'{ alias.name } as { alias.asname }'

      return alias.name


   @classmethod
   def sorted_aliases( cls, aliases: list[ ast.alias ] ) -> list[ ast.alias ]:
      if any( alias.name == '*' for alias in aliases ):
         return aliases

      return sorted(
         aliases,
         key=lambda alias: cls.format_alias( alias ).lower() )


   @classmethod
   def get_import_module( cls, node: ast.Import | ast.ImportFrom ) -> str:
      if isinstance( node, ast.Import ):
         return node.names[ 0 ].name

      return f'{ "." * node.level }{ node.module or "" }'


   @classmethod
   def get_import_root( cls, module: str ) -> str:
      if module.startswith( '.' ):
         return ''

      return module.split( '.', 1 )[ 0 ]


   @classmethod
   def classify_import_group( cls, node: ast.Import | ast.ImportFrom ) -> str:
      module = cls.get_import_module( node )

      if isinstance( node, ast.ImportFrom ) and node.module == '__future__':
         return '0-future'

      if module.startswith( '.' ):
         return '3-project'

      root = cls.get_import_root( module )

      if root in sys.stdlib_module_names:
         return '1-stdlib'

      if root in cls.PROJECT_IMPORT_ROOTS:
         return '3-project'

      return '2-third-party'


   @classmethod
   def format_import_node( cls, node: ast.Import | ast.ImportFrom ) -> str:
      aliases = cls.sorted_aliases( node.names )
      alias_text = TextValues.join_comma( [
         cls.format_alias( alias )
         for alias in aliases
      ] )

      if isinstance( node, ast.Import ):
         return f'import { alias_text }'

      module = f'{ "." * node.level }{ node.module or "" }'
      return f'from { module } import { alias_text }'


   @classmethod
   def get_import_sort_key( cls, node: ast.Import | ast.ImportFrom ) -> ImportSortKey:
      module = cls.get_import_module( node ).lstrip( '.' )
      aliases = cls.sorted_aliases( node.names )
      first_alias = cls.format_alias( aliases[ 0 ] ) if aliases else ''

      return ImportSortKey(
         module.lower(),
         first_alias.lower() )


   @classmethod
   def build_import_declaration( cls, node: ast.Import | ast.ImportFrom ) -> ImportDeclaration:
      return ImportDeclaration(
         group=cls.classify_import_group( node ),
         sort_key=cls.get_import_sort_key( node ),
         text=cls.format_import_node( node ) )


   @classmethod
   def format_import_groups( cls, declarations: list[ ImportDeclaration ] ) -> str:
      grouped: dict[ str, list[ ImportDeclaration ] ] = {}

      for declaration in declarations:
         grouped.setdefault( declaration.group, [] ).append( declaration )

      blocks = []

      for group in sorted( grouped ):
         block = TextValues.join_lines( [
            declaration.text
            for declaration in sorted(
               grouped[ group ],
               key=lambda declaration: declaration.sort_key )
         ] )
         blocks.append( block )

      return TextValues.join_paragraphs( blocks )


   @classmethod
   def build_expected_import_block( cls, import_nodes: list[ ast.Import | ast.ImportFrom ] ) -> str:
      return cls.format_import_groups( [
         cls.build_import_declaration( node )
         for node in import_nodes
      ] )


   @classmethod
   def get_import_block_line_range(
         cls,
         import_nodes: list[ ast.Import | ast.ImportFrom ] ) -> ImportBlockLineRange:
      first_line = min( node.lineno for node in import_nodes )
      last_line = max( node.end_lineno or node.lineno for node in import_nodes )

      return ImportBlockLineRange( first_line, last_line )
