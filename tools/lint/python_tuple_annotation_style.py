from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_annotation_type_name import PythonAnnotationTypeName


class PythonTupleAnnotationStyle():
   @classmethod
   def is_ellipsis_node( cls, node: ast.expr ) -> bool:
      return isinstance( node, ast.Constant ) and node.value is Ellipsis


   @classmethod
   def is_variadic_tuple_annotation( cls, node: ast.expr ) -> bool:
      if not isinstance( node, ast.Subscript ):
         return False

      if PythonAnnotationTypeName.get_name( node.value ) not in { 'tuple', 'Tuple' }:
         return False

      slice_node = node.slice

      if not isinstance( slice_node, ast.Tuple ) or len( slice_node.elts ) < 2:
         return False

      return cls.is_ellipsis_node( slice_node.elts[ -1 ] )


   @classmethod
   def is_tuple_annotation( cls, node: ast.expr ) -> bool:
      return (
         isinstance( node, ast.Subscript )
         and PythonAnnotationTypeName.get_name( node.value ) in { 'tuple', 'Tuple' }
      )


   @classmethod
   def is_dict_key_tuple( cls, node: ast.expr, parents: dict[ ast.AST, ast.AST ] ) -> bool:
      parent = parents.get( node )

      if not isinstance( parent, ast.Tuple ) or parent.elts == [] or parent.elts[ 0 ] is not node:
         return False

      mapping = parents.get( parent )

      if not isinstance( mapping, ast.Subscript ):
         return False

      return PythonAnnotationTypeName.get_name( mapping.value ) in { 'dict', 'Dict', 'Mapping' }


   @classmethod
   def is_date_type( cls, node: ast.expr ) -> bool:
      if isinstance( node, ast.Name ) and node.id == 'date':
         return True

      if isinstance( node, ast.Attribute ) and node.attr == 'date':
         return True

      if isinstance( node, ast.BinOp ) and isinstance( node.op, ast.BitOr ):
         sides = ( node.left, node.right )
         return (
            any( cls.is_date_type( side ) for side in sides )
            and any( isinstance( side, ast.Constant ) and side.value is None for side in sides )
         )

      return False


   @classmethod
   def date_tuple_nodes( cls, annotation: ast.expr | None ) -> list[ ast.expr ]:
      if annotation is None:
         return []

      found: list[ ast.expr ] = []

      for child in ast.walk( annotation ):
         if not isinstance( child, ast.Subscript ):
            continue

         if PythonAnnotationTypeName.get_name( child.value ) not in { 'tuple', 'Tuple' }:
            continue

         elements = child.slice.elts if isinstance( child.slice, ast.Tuple ) else [ child.slice ]

         if elements == [] or any( cls.is_ellipsis_node( element ) for element in elements ):
            continue

         if all( cls.is_date_type( element ) for element in elements ):
            found.append( child )

      return found


   @classmethod
   def report_tuple_type(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.expr,
         parents: dict[ ast.AST, ast.AST ] ) -> None:
      if cls.is_variadic_tuple_annotation( node ):
         message_key = 'lint.messages.variadicTuple'
      elif node in cls.date_tuple_nodes( node ):
         message_key = 'lint.messages.dateTuple'
      elif cls.is_dict_key_tuple( node, parents ):
         message_key = 'lint.messages.tupleDictKey'
      else:
         message_key = 'lint.messages.tupleRecord'

      HouseStyleViolationReporter.add_violation(
         violations,
         path,
         node.lineno or 1,
         ( node.col_offset or 0 ) + 1,
         AppStringProvider.format( message_key ) )
