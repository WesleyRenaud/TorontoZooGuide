from __future__ import annotations

import ast
from fnmatch import fnmatch
from pathlib import Path
import sys
import tomllib
from typing import Any

from api.app_string_provider import AppStringProvider
from tools.lint.import_block_line_range import ImportBlockLineRange
from tools.lint.import_declaration import ImportDeclaration
from tools.lint.import_sort_key import ImportSortKey
from tools.lint.project_root import ProjectRoot


class PythonImportStyle():
   PROJECT_IMPORT_ROOTS = {
      'api',
      'conftest',
      'tests',
      'tools',
   }
   ROOT = ProjectRoot.find()
   SHOULD_FIX = '--fix' in sys.argv


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      try:
         return path.relative_to( cls.ROOT ).as_posix()

      except ValueError:
         return path.as_posix()


   @classmethod
   def load_style_config( cls ) -> dict[ str, Any ]:
      pyproject_path = cls.ROOT / 'pyproject.toml'

      if not pyproject_path.exists():
         return {}

      return (
         tomllib.loads( pyproject_path.read_text() )
         .get( 'tool', {} )
         .get( 'tzg_python_style', {} )
      )


   @classmethod
   def is_excluded_path( cls, path: Path, excluded_patterns: list[ str ] ) -> bool:
      relative_path = path.relative_to( cls.ROOT ).as_posix()

      if any( part in { '.git', '__pycache__', 'node_modules' } for part in path.parts ):
         return True

      for pattern in excluded_patterns:
         if fnmatch( relative_path, pattern ):
            return True

      return False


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

         display_path = cls.get_display_path( path )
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
         text = cls.format_import_node( node )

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
      import_block = cls.build_expected_import_block( unique_imports ).splitlines()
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
         '\n'.join( updated_lines )
         + ( '\n' if file_text.endswith( '\n' ) else '' ) )

      return True


   @classmethod
   def get_import_preamble_nodes( cls, tree: ast.Module ) -> list[ ast.Import | ast.ImportFrom ]:
      return cls.get_allowed_import_nodes( tree )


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
      alias_text = ', '.join( cls.format_alias( alias ) for alias in aliases )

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
         block = '\n'.join(
            declaration.text
            for declaration in sorted(
               grouped[ group ],
               key=lambda declaration: declaration.sort_key )
         )
         blocks.append( block )

      return '\n\n'.join( blocks )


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


   @classmethod
   def check_file( cls, path: Path ) -> list[ str ]:
      file_text = path.read_text()

      try:
         tree = ast.parse( file_text )
      except SyntaxError:
         return []

      if cls.SHOULD_FIX:
         if cls.hoist_inline_imports( path ):
            file_text = path.read_text()
            tree = ast.parse( file_text )

      violations = cls.find_inline_import_violations( path, tree )

      if violations and not cls.SHOULD_FIX:
         return violations

      import_nodes = cls.get_import_preamble_nodes( tree )

      if not import_nodes:
         return violations

      start_line, end_line = cls.get_import_block_line_range( import_nodes )
      lines = file_text.splitlines()
      current_block = '\n'.join( lines[ start_line - 1:end_line ] ).strip()
      expected_block = cls.build_expected_import_block( import_nodes )

      if current_block != expected_block:
         if cls.SHOULD_FIX:
            updated_lines = [
               *lines[ :start_line - 1 ],
               *expected_block.splitlines(),
               *lines[ end_line: ],
            ]
            path.write_text(
               '\n'.join( updated_lines )
               + ( '\n' if file_text.endswith( '\n' ) else '' ) )
         else:
            violations.append(
               AppStringProvider.format(
                  'lint.messages.unsortedImports',
                  path=cls.get_display_path( path ) ) )

      return violations


   @classmethod
   def main( cls ) -> int:
      style_config = cls.load_style_config()
      excluded_patterns = style_config.get( 'exclude', [] )
      violations: list[ str ] = []

      for path in sorted( cls.ROOT.rglob( '*.py' ) ):
         if cls.is_excluded_path( path, excluded_patterns ):
            continue

         violations.extend( cls.check_file( path ) )

      if not violations:
         return 0

      if not cls.SHOULD_FIX:
         print( AppStringProvider.format( 'lint.messages.pythonImportHeader' ) )

         for violation in violations:
            print( violation )

         print( AppStringProvider.format( 'lint.messages.pythonImportFix' ) )
         return 1

      return 0


if __name__ == '__main__':
   raise SystemExit( PythonImportStyle.main() )
