from __future__ import annotations

import ast
from collections import deque
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter


class PythonTypeAnnotationStyle():
   DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES = frozenset( { 'Iterable', 'Sequence' } )


   @classmethod
   def is_str_object_mapping_annotation( cls, node: ast.expr ) -> bool:
      if not isinstance( node, ast.Subscript ):
         return False

      if not isinstance( node.value, ast.Name ) or node.value.id not in { 'dict', 'Mapping' }:
         return False

      if not isinstance( node.slice, ast.Tuple ) or len( node.slice.elts ) != 2:
         return False

      key_type, value_type = node.slice.elts

      return (
         isinstance( key_type, ast.Name )
         and key_type.id == 'str'
         and isinstance( value_type, ast.Name )
         and value_type.id == 'object' )


   @classmethod
   def allowed_object_name_nodes( cls, annotation: ast.expr | None ) -> set[ ast.AST ]:
      if annotation is None:
         return set()

      allowed_object_nodes: set[ ast.AST ] = set()

      for node in ast.walk( annotation ):
         if cls.is_str_object_mapping_annotation( node ):
            allowed_object_nodes.add( node.slice.elts[ 1 ] )

      return allowed_object_nodes


   @classmethod
   def annotation_uses_disallowed_object( cls, annotation: ast.expr | None ) -> bool:
      if annotation is None:
         return False

      allowed_object_nodes = cls.allowed_object_name_nodes( annotation )

      for child in ast.walk( annotation ):
         if isinstance( child, ast.Name ) and child.id == 'object' and child not in allowed_object_nodes:
            return True

      return False


   @classmethod
   def annotation_type_name( cls, node: ast.expr ) -> str | None:
      if isinstance( node, ast.Name ):
         return node.id

      if isinstance( node, ast.Attribute ):
         return node.attr

      return None


   @classmethod
   def is_ellipsis_node( cls, node: ast.expr ) -> bool:
      return isinstance( node, ast.Constant ) and node.value is Ellipsis


   @classmethod
   def is_variadic_tuple_annotation( cls, node: ast.expr ) -> bool:
      if not isinstance( node, ast.Subscript ):
         return False

      if cls.annotation_type_name( node.value ) not in { 'tuple', 'Tuple' }:
         return False

      slice_node = node.slice

      if not isinstance( slice_node, ast.Tuple ) or len( slice_node.elts ) < 2:
         return False

      return cls.is_ellipsis_node( slice_node.elts[ -1 ] )


   @classmethod
   def is_tuple_annotation( cls, node: ast.expr ) -> bool:
      return (
         isinstance( node, ast.Subscript )
         and cls.annotation_type_name( node.value ) in { 'tuple', 'Tuple' }
      )


   @classmethod
   def is_dict_key_tuple( cls, node: ast.expr, parents: dict[ ast.AST, ast.AST ] ) -> bool:
      parent = parents.get( node )

      if not isinstance( parent, ast.Tuple ) or parent.elts == [] or parent.elts[ 0 ] is not node:
         return False

      mapping = parents.get( parent )

      if not isinstance( mapping, ast.Subscript ):
         return False

      return cls.annotation_type_name( mapping.value ) in { 'dict', 'Dict', 'Mapping' }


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

         if cls.annotation_type_name( child.value ) not in { 'tuple', 'Tuple' }:
            continue

         elements = child.slice.elts if isinstance( child.slice, ast.Tuple ) else [ child.slice ]

         if elements == [] or any( cls.is_ellipsis_node( element ) for element in elements ):
            continue

         if all( cls.is_date_type( element ) for element in elements ):
            found.append( child )

      return found


   @classmethod
   def disallowed_homogeneous_collection_message( cls, node: ast.expr ) -> str | None:
      if isinstance( node, ast.Subscript ):
         subscript_name = cls.annotation_type_name( node.value )

         if subscript_name in cls.DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES:
            return AppStringProvider.format(
               'lint.messages.homogeneousCollection',
               name=subscript_name )

         return None

      type_name = cls.annotation_type_name( node )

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


   @classmethod
   def check_file(
         cls,
         path: Path,
         tree: ast.AST ) -> list[ HouseStyleViolation ]:
      import_violations: list[ HouseStyleViolation ] = []
      tuple_violations: list[ HouseStyleViolation ] = []
      annotation_violations: list[ HouseStyleViolation ] = []
      parents: dict[ ast.AST, ast.AST ] = {}
      pending: deque[ ast.AST ] = deque( [ tree ] )

      while pending:
         node = pending.popleft()

         if isinstance( node, ( ast.Import, ast.ImportFrom ) ):
            cls.report_disallowed_collection_import( import_violations, path, node )
         elif isinstance( node, ast.AnnAssign ):
            cls.report_disallowed_homogeneous_collections(
               annotation_violations,
               path,
               node.annotation )
         elif isinstance( node, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
            cls.report_callable_annotations( annotation_violations, path, node )

         if isinstance( node, ast.expr ) and cls.is_tuple_annotation( node ):
            cls.report_tuple_type( tuple_violations, path, node, parents )

         for child in ast.iter_child_nodes( node ):
            parents[ child ] = node
            pending.append( child )

      return [
         *import_violations,
         *tuple_violations,
         *annotation_violations,
      ]


   @classmethod
   def report_callable_annotations(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      cls.report_argument_annotations( violations, path, node )
      cls.report_vararg_annotation( violations, path, node )
      cls.report_kwarg_annotation( violations, path, node )
      cls.report_return_annotation( violations, path, node )


   @classmethod
   def report_argument_annotations(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      all_arguments = [
         *node.args.posonlyargs,
         *node.args.args,
         *node.args.kwonlyargs,
      ]

      for arg in all_arguments:
         if arg.arg in { 'self', 'cls' }:
            continue

         cls.report_argument_annotation( violations, path, node, arg )


   @classmethod
   def report_argument_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef,
         arg: ast.arg ) -> None:
      if arg.annotation is None:
         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            arg.lineno or node.lineno,
            ( arg.col_offset or 0 ) + 1,
            AppStringProvider.format(
               'lint.messages.missingArgumentType',
               name=arg.arg ) )
         return

      if cls.annotation_uses_disallowed_object( arg.annotation ):
         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            arg.lineno or node.lineno,
            ( arg.col_offset or 0 ) + 1,
            AppStringProvider.format(
               'lint.messages.objectArgumentType',
               name=arg.arg ) )

      cls.report_disallowed_homogeneous_collections( violations, path, arg.annotation )


   @classmethod
   def report_variadic_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef,
         argument: ast.arg | None,
         missing_message_key: str ) -> None:
      if argument is None:
         return

      if argument.annotation is not None:
         cls.report_disallowed_homogeneous_collections( violations, path, argument.annotation )
         return

      HouseStyleViolationReporter.add_violation(
         violations,
         path,
         argument.lineno or node.lineno,
         ( argument.col_offset or 0 ) + 1,
         AppStringProvider.format(
            missing_message_key,
            name=argument.arg ) )


   @classmethod
   def report_vararg_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      cls.report_variadic_annotation(
         violations,
         path,
         node,
         node.args.vararg,
         'lint.messages.missingVarargType' )


   @classmethod
   def report_kwarg_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      cls.report_variadic_annotation(
         violations,
         path,
         node,
         node.args.kwarg,
         'lint.messages.missingKwargType' )


   @classmethod
   def missing_return_message( cls, name: str ) -> str:
      if name == '__init__':
         return AppStringProvider.format( 'lint.messages.missingInitReturn' )

      return AppStringProvider.format(
         'lint.messages.missingReturnType',
         name=name )


   @classmethod
   def report_return_annotation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.FunctionDef | ast.AsyncFunctionDef ) -> None:
      if node.returns is None:
         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            node.lineno,
            1,
            cls.missing_return_message( node.name ) )

         return

      if cls.annotation_uses_disallowed_object( node.returns ):
         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            node.returns.lineno or node.lineno,
            ( node.returns.col_offset or 0 ) + 1,
            AppStringProvider.format(
               'lint.messages.objectReturnType',
               name=node.name ) )

      cls.report_disallowed_homogeneous_collections( violations, path, node.returns )
