from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_annotation_type_name import PythonAnnotationTypeName


class PythonHomogeneousCollectionStyle():
   DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES = frozenset( { 'Iterable', 'Sequence' } )


   @classmethod
   def disallowed_homogeneous_collection_message( cls, node: ast.expr ) -> str | None:
      if isinstance( node, ast.Subscript ):
         subscript_name = PythonAnnotationTypeName.get_name( node.value )

         if subscript_name in cls.DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES:
            return AppStringProvider.format(
               'lint.messages.homogeneousCollection',
               name=subscript_name )

         return None

      type_name = PythonAnnotationTypeName.get_name( node )

      if type_name in cls.DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES:
         return AppStringProvider.format(
            'lint.messages.homogeneousCollection',
            name=type_name )

      return None


   @classmethod
   def iter_disallowed_homogeneous_collection_nodes(
         cls,
         annotation: ast.expr | None ) -> list[ ast.expr ]:
      if annotation is None:
         return []

      subscript_values = {
         child.value
         for child in ast.walk( annotation )
         if isinstance( child, ast.Subscript )
      }
      disallowed_nodes: list[ ast.expr ] = []

      for child in ast.walk( annotation ):
         if not isinstance( child, ast.expr ):
            continue

         if child in subscript_values:
            continue

         if cls.disallowed_homogeneous_collection_message( child ) is not None:
            disallowed_nodes.append( child )

      return disallowed_nodes


   @classmethod
   def report_disallowed_homogeneous_collections(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         annotation: ast.expr | None ) -> None:
      for node in cls.iter_disallowed_homogeneous_collection_nodes( annotation ):
         message = cls.disallowed_homogeneous_collection_message( node )

         if message is None:
            continue

         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            node.lineno or 1,
            ( node.col_offset or 0 ) + 1,
            message )


   @classmethod
   def report_disallowed_collection_import(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.Import | ast.ImportFrom ) -> None:
      for alias in node.names:
         imported_name = alias.name.rsplit( '.', 1 )[ -1 ]

         if imported_name not in cls.DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES:
            continue

         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            node.lineno,
            ( node.col_offset or 0 ) + 1,
            AppStringProvider.format(
               'lint.messages.doNotImportCollection',
               name=imported_name ) )
