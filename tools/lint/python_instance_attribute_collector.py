from __future__ import annotations

import ast


class PythonInstanceAttributeCollector():


   @classmethod
   def self_attribute_targets( cls, target: ast.AST ) -> list[ ast.Attribute ]:
      if isinstance( target, ast.Attribute ) and isinstance( target.value, ast.Name ):
         if target.value.id == 'self':
            return [ target ]

         return []

      if isinstance( target, ( ast.Tuple, ast.List ) ):
         attributes: list[ ast.Attribute ] = []

         for element in target.elts:
            attributes.extend( cls.self_attribute_targets( element ) )

         return attributes

      return []


   @classmethod
   def instance_attribute_targets( cls, node: ast.AST ) -> list[ ast.Attribute ]:
      if isinstance( node, ast.Assign ):
         targets = node.targets
      elif isinstance( node, ( ast.AnnAssign, ast.AugAssign ) ):
         targets = [ node.target ]
      else:
         return []

      attributes: list[ ast.Attribute ] = []

      for target in targets:
         attributes.extend( cls.self_attribute_targets( target ) )

      return attributes


   @classmethod
   def method_instance_attributes( cls, node: ast.AST ) -> list[ ast.Attribute ]:
      attributes: list[ ast.Attribute ] = []

      for child in ast.iter_child_nodes( node ):
         if isinstance( child, ast.ClassDef ):
            continue

         attributes.extend( cls.instance_attribute_targets( child ) )
         attributes.extend( cls.method_instance_attributes( child ) )

      return attributes
