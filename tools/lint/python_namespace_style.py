from __future__ import annotations

import ast
from fnmatch import fnmatch
from pathlib import Path, PurePosixPath
import tomllib
from typing import Any

from api.app_string_provider import AppStringProvider
from tools.lint.project_root import ProjectRoot


class PythonNamespaceStyle():
   ROOT = ProjectRoot.find()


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
         .get( 'tzg_python_namespace_style', {} )
      )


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
   def namespace_holder_class_name( cls, path: Path ) -> str | None:
      stem = path.stem

      if stem in { 'paths', 'types', 'constants', 'data' }:
         return cls.snake_to_pascal( stem )

      if stem.endswith( '_routes' ):
         return cls.snake_to_pascal( stem )

      return None


   @classmethod
   def build_namespace_holder_modules( cls, include: list[ str ] ) -> dict[ str, str ]:
      modules: dict[ str, str ] = {}

      for pattern in include:
         for path in cls.ROOT.glob( pattern ):
            class_name = cls.namespace_holder_class_name( path )

            if class_name == None:
               continue

            modules[ path.stem ] = class_name

      return modules


   @classmethod
   def is_module_level_reexport( cls, node: ast.AST ) -> bool:
      if not isinstance( node, ast.Assign ):
         return False

      if not isinstance( node.value, ast.Attribute ):
         return False

      if not isinstance( node.value.value, ast.Name ):
         return False

      for target in node.targets:
         if not isinstance( target, ast.Name ):
            continue

         if target.id == node.value.attr:
            return True

      return False


   @classmethod
   def import_module_stem( cls, module: str | None ) -> str | None:
      if module == None:
         return None

      return module.rsplit( '.', 1 )[ -1 ]


   @classmethod
   def check_file(
         cls,
         path: Path,
         namespace_modules: dict[ str, str ] ) -> list[ str ]:
      display_path = cls.get_display_path( path )

      try:
         tree = ast.parse( path.read_text() )
      except SyntaxError as error:
         return [ AppStringProvider.format(
            'lint.messages.syntaxError',
            path=display_path,
            error=error ) ]

      violations: list[ str ] = []

      for node in tree.body:
         if cls.is_module_level_reexport( node ):
            assert isinstance( node, ast.Assign )
            assert isinstance( node.value, ast.Attribute )
            violations.append( AppStringProvider.format(
               'lint.messages.reexport',
               path=display_path,
               line=node.lineno,
               name=node.value.attr,
               owner=node.value.value.id ) )
            continue

         if not isinstance( node, ast.ImportFrom ):
            continue

         module_stem = cls.import_module_stem( node.module )
         class_name = namespace_modules.get( module_stem ) if module_stem != None else None

         if class_name == None:
            continue

         for alias in node.names:
            if alias.name == class_name:
               continue

            violations.append( AppStringProvider.format(
               'lint.messages.namespaceImport',
               path=display_path,
               line=node.lineno,
               name=alias.name,
               module=module_stem,
               className=class_name ) )

      return violations


   @classmethod
   def main( cls ) -> int:
      config = cls.load_config()
      include = config.get(
         'include',
         [ 'api/**/*.py', 'tests/**/*.py', 'tools/checks/**/*.py', 'tools/fix/**/*.py' ],
      )
      excluded_patterns = config.get( 'exclude', [] )
      namespace_modules = cls.build_namespace_holder_modules( include )
      violations: list[ str ] = []

      for pattern in include:
         for path in sorted( cls.ROOT.glob( pattern ) ):
            if cls.is_excluded_path( path, excluded_patterns ):
               continue

            violations.extend( cls.check_file( path, namespace_modules ) )

      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( AppStringProvider.format(
         'lint.messages.foundNamespaceViolations',
         count=len( violations ) ) )
      return 1


if __name__ == '__main__':
   raise SystemExit( PythonNamespaceStyle.main() )
