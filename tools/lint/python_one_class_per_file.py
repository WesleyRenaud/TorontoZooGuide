from __future__ import annotations

import ast
from fnmatch import fnmatch
import json
from pathlib import Path, PurePosixPath
import tomllib
from typing import Any

from api.app_string_provider import AppStringProvider
from tools.lint.project_root import ProjectRoot


class PythonOneClassPerFile():
   ROOT = ProjectRoot.find()
   SHARED_ENUMS_CATALOG_PATH = ROOT / 'shared' / 'enums' / 'catalog.json'


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      try:
         return path.relative_to( cls.ROOT ).as_posix()

      except ValueError:
         return path.as_posix()


   @classmethod
   def load_config( cls ) -> dict[ str, Any ]:
      pyproject_path = cls.ROOT / 'pyproject.toml'

      if not pyproject_path.exists():
         return {}

      return (
         tomllib.loads( pyproject_path.read_text() )
         .get( 'tool', {} )
         .get( 'tzg_python_one_class_per_file', {} )
      )


   @classmethod
   def load_shared_enum_python_modules( cls ) -> set[ str ]:
      if not cls.SHARED_ENUMS_CATALOG_PATH.exists():
         return set()

      catalog = json.loads( cls.SHARED_ENUMS_CATALOG_PATH.read_text( encoding='utf-8' ) )
      return {
         entry[ 'pythonModule' ]
         for entry in catalog.get( 'enums', [] )
         if isinstance( entry.get( 'pythonModule' ), str )
      }


   @classmethod
   def snake_to_pascal( cls, stem: str ) -> str:
      return ''.join( word.capitalize() for word in stem.split( '_' ) )


   @classmethod
   def is_excluded_path( cls, path: Path, patterns: list[ str ] ) -> bool:
      display_path = cls.get_display_path( path )

      for pattern in patterns:
         if PurePosixPath( display_path ).match( pattern ):
            return True

         if fnmatch( display_path, pattern ):
            return True

      return False


   @classmethod
   def assigned_names( cls, node: ast.AST ) -> list[ str ]:
      if isinstance( node, ast.Assign ):
         return [
            target.id
            for target in node.targets
            if isinstance( target, ast.Name )
         ]

      if isinstance( node, ast.AnnAssign ) and isinstance( node.target, ast.Name ):
         return [ node.target.id ]

      return []


   @classmethod
   def names_loaded_in( cls, node: ast.AST ) -> set[ str ]:
      return {
         child.id
         for child in ast.walk( node )
         if isinstance( child, ast.Name ) and isinstance( child.ctx, ast.Load )
      }


   @classmethod
   def outside_class_violations( cls, path: Path ) -> list[ str ]:
      display_path = cls.get_display_path( path )

      try:
         tree = ast.parse( path.read_text() )
      except SyntaxError as error:
         return [ AppStringProvider.format(
            'lint.messages.syntaxError',
            path=display_path,
            error=error ) ]

      loops = [
         node
         for node in tree.body
         if isinstance( node, ast.For )
      ]

      if len( loops ) == 0:
         return []

      used_names: set[ str ] = set()

      for loop in loops:
         used_names.update( cls.names_loaded_in( loop ) )

      violations: list[ str ] = []

      for node in tree.body:
         if isinstance( node, ast.For ):
            violations.append( AppStringProvider.format(
               'lint.messages.moduleForLoop',
               path=display_path,
               line=node.lineno ) )
            continue

         for name in cls.assigned_names( node ):
            if name not in used_names:
               continue

            violations.append( AppStringProvider.format(
               'lint.messages.nameInsideClass',
               path=display_path,
               line=node.lineno,
               name=name ) )

      return violations


   @classmethod
   def class_names( cls, path: Path ) -> list[ str ]:
      try:
         tree = ast.parse( path.read_text() )
      except SyntaxError as error:
         raise ValueError( AppStringProvider.format(
            'lint.messages.syntaxError',
            path=cls.get_display_path( path ),
            error=error ) ) from error

      return [
         node.name
         for node in tree.body
         if isinstance( node, ast.ClassDef )
      ]


   @classmethod
   def check_file( cls, path: Path ) -> list[ str ]:
      classes = cls.class_names( path )
      expected = cls.snake_to_pascal( path.stem )
      display_path = cls.get_display_path( path )
      violations: list[ str ] = []

      if len( classes ) == 0:
         violations.append( AppStringProvider.format(
            'lint.messages.oneClassNone',
            path=display_path,
            expected=expected ) )
         return violations

      if len( classes ) > 1:
         violations.append( AppStringProvider.format(
            'lint.messages.oneClassMany',
            path=display_path,
            count=len( classes ),
            names=', '.join( classes ) ) )
         return violations

      if classes[ 0 ] != expected:
         violations.append( AppStringProvider.format(
            'lint.messages.classNameMismatch',
            path=display_path,
            name=classes[ 0 ],
            expected=expected ) )

      return violations


   @classmethod
   def iter_python_files( cls, include: list[ str ] ) -> list[ Path ]:
      paths: set[ Path ] = set()

      for pattern in include:
         paths.update( cls.ROOT.glob( pattern ) )

      return sorted( paths )


   @classmethod
   def main( cls ) -> int:
      config = cls.load_config()
      include = config.get( 'include', [ 'api/**/*.py', 'tools/checks/**/*.py', 'tools/fix/**/*.py' ] )
      excluded_patterns = config.get( 'exclude', [] )
      shared_enum_modules = cls.load_shared_enum_python_modules()
      violations: list[ str ] = []

      for path in cls.iter_python_files( include ):
         if path.name in ( '__init__.py', '__main__.py' ):
            continue

         display_path = cls.get_display_path( path )
         violations.extend( cls.outside_class_violations( path ) )

         if display_path in shared_enum_modules:
            continue

         if cls.is_excluded_path( path, excluded_patterns ):
            continue

         try:
            violations.extend( cls.check_file( path ) )
         except ValueError as error:
            violations.append( str( error ) )

      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( AppStringProvider.format(
         'lint.messages.foundOneClassViolations',
         count=len( violations ) ) )
      return 1


if __name__ == '__main__':
   raise SystemExit( PythonOneClassPerFile.main() )
