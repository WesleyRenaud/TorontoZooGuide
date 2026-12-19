from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_lint_paths import PythonLintPaths


class PythonModuleLoopStyle():
   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return PythonLintPaths.get_display_path( path, PythonLintPaths.ROOT )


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
   def module_loops( cls, tree: ast.Module ) -> list[ ast.For ]:
      return [
         node
         for node in tree.body
         if isinstance( node, ast.For )
      ]


   @classmethod
   def names_used_by_loops( cls, loops: list[ ast.For ] ) -> set[ str ]:
      used_names: set[ str ] = set()

      for loop in loops:
         used_names.update( cls.names_loaded_in( loop ) )

      return used_names


   @classmethod
   def loop_violation( cls, display_path: str, loop: ast.For ) -> str:
      return AppStringProvider.format(
         'lint.messages.moduleForLoop',
         path=display_path,
         line=loop.lineno )


   @classmethod
   def assigned_name_violations(
         cls,
         display_path: str,
         node: ast.AST,
         used_names: set[ str ] ) -> list[ str ]:
      return [
         AppStringProvider.format(
            'lint.messages.nameInsideClass',
            path=display_path,
            line=node.lineno,
            name=name )
         for name in cls.assigned_names( node )
         if name in used_names
      ]


   @classmethod
   def violations_in_tree( cls, display_path: str, tree: ast.Module ) -> list[ str ]:
      loops = cls.module_loops( tree )

      if len( loops ) == 0:
         return []

      used_names = cls.names_used_by_loops( loops )
      violations: list[ str ] = []

      for node in tree.body:
         if isinstance( node, ast.For ):
            violations.append( cls.loop_violation( display_path, node ) )
            continue

         violations.extend( cls.assigned_name_violations( display_path, node, used_names ) )

      return violations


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

      return cls.violations_in_tree( display_path, tree )
