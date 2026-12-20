from __future__ import annotations

import ast
from pathlib import Path
import re

from api.app_string_provider import AppStringProvider
from tools.lint.class_parents import ClassParents
from tools.lint.method_definition import MethodDefinition
from tools.lint.python_unused_method_candidates import PythonUnusedMethodCandidates


class PythonUnusedMethodCandidateCollector():
   DUNDER_PATTERN = re.compile( AppStringProvider.values()[ 'lint.dunderMethod' ] )
   DYNAMIC_DISPATCH_PATTERNS = {
      'BaseHTTPRequestHandler': re.compile( AppStringProvider.values()[ 'lint.httpHandlerMethod' ] ),
      'NodeVisitor': re.compile( AppStringProvider.values()[ 'lint.visitorMethod' ] ),
   }


   @classmethod
   def parent_names( cls, node: ast.ClassDef ) -> list[ str ]:
      names: list[ str ] = []

      for base in node.bases:
         if isinstance( base, ast.Subscript ):
            base = base.value

         if isinstance( base, ast.Name ):
            names.append( base.id )
         elif isinstance( base, ast.Attribute ):
            names.append( base.attr )

      return names


   @classmethod
   def is_dispatched_dynamically( cls, name: str, parent_names: list[ str ] ) -> bool:
      for parent_name in parent_names:
         pattern = cls.DYNAMIC_DISPATCH_PATTERNS.get( parent_name )

         if pattern is not None and pattern.match( name ):
            return True

      return False


   @classmethod
   def is_exempt_method( cls, name: str, parent_names: list[ str ] ) -> bool:
      if cls.DUNDER_PATTERN.match( name ):
         return True

      return cls.is_dispatched_dynamically( name, parent_names )


   @classmethod
   def class_methods(
         cls,
         path: Path,
         node: ast.ClassDef,
         parent_names: list[ str ] ) -> list[ MethodDefinition ]:
      return [
         MethodDefinition( path, item.lineno, node.name, item.name )
         for item in node.body
         if isinstance( item, ( ast.FunctionDef, ast.AsyncFunctionDef ) )
         and not cls.is_exempt_method( item.name, parent_names )
      ]


   @classmethod
   def record_class_parents(
         cls,
         class_parents: list[ ClassParents ],
         entry: ClassParents ) -> None:
      for index, recorded in enumerate( class_parents ):
         if recorded.class_name == entry.class_name:
            class_parents[ index ] = entry
            return

      class_parents.append( entry )


   @classmethod
   def collect_class(
         cls,
         path: Path,
         node: ast.ClassDef,
         class_parents: list[ ClassParents ],
         methods: list[ MethodDefinition ] ) -> None:
      parent_names = cls.parent_names( node )
      cls.record_class_parents( class_parents, ClassParents( node.name, parent_names ) )
      methods.extend( cls.class_methods( path, node, parent_names ) )


   @classmethod
   def collect(
         cls,
         trees: dict[ Path, ast.Module ] ) -> PythonUnusedMethodCandidates:
      class_parents: list[ ClassParents ] = []
      methods: list[ MethodDefinition ] = []

      for path, tree in trees.items():
         for node in ast.walk( tree ):
            if isinstance( node, ast.ClassDef ):
               cls.collect_class( path, node, class_parents, methods )

      return PythonUnusedMethodCandidates( class_parents, methods )
