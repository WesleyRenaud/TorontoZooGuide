from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_namespace_file_selection import PythonNamespaceFileSelection


class PythonNamespaceImportStyle():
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
   def import_violations(
         cls,
         node: ast.ImportFrom,
         display_path: str,
         namespace_modules: dict[ str, str ] ) -> list[ str ]:
      module_stem = cls.import_module_stem( node.module )
      class_name = namespace_modules.get( module_stem ) if module_stem != None else None

      if class_name == None or module_stem == None:
         return []

      violations: list[ str ] = []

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
   def check_file(
         cls,
         path: Path,
         namespace_modules: dict[ str, str ] ) -> list[ str ]:
      display_path = PythonNamespaceFileSelection.get_display_path( path )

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
            violations.append( AppStringProvider.format(
               'lint.messages.reexport',
               path=display_path,
               line=node.lineno,
               name=node.value.attr,
               owner=node.value.value.id ) )
            continue

         if not isinstance( node, ast.ImportFrom ):
            continue

         violations.extend( cls.import_violations( node, display_path, namespace_modules ) )

      return violations
