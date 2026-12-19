from __future__ import annotations

import ast


class PythonObjectAnnotationStyle():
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
