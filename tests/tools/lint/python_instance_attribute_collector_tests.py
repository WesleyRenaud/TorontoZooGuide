from __future__ import annotations

import ast

from tools.lint.python_instance_attribute_collector import PythonInstanceAttributeCollector


def _attrs( attributes: list[ ast.Attribute ] ) -> list[ str ]:
   return [ attribute.attr for attribute in attributes ]


def Test_SelfAttributeTargets_TestSelfAttribute_ExpectAttribute() -> None:
   target = ast.parse( 'self.x = 1\n' ).body[ 0 ].targets[ 0 ]

   assert _attrs( PythonInstanceAttributeCollector.self_attribute_targets( target ) ) == [ 'x' ]


def Test_SelfAttributeTargets_TestOtherOwner_ExpectNoAttributes() -> None:
   target = ast.parse( 'other.x = 1\n' ).body[ 0 ].targets[ 0 ]

   assert PythonInstanceAttributeCollector.self_attribute_targets( target ) == []


def Test_SelfAttributeTargets_TestNestedTupleAndList_ExpectSelfAttributes() -> None:
   target = ast.parse( '( self.a, [ self.b, other.c, d ] ) = values\n' ).body[ 0 ].targets[ 0 ]

   assert _attrs( PythonInstanceAttributeCollector.self_attribute_targets( target ) ) == [ 'a', 'b' ]


def Test_SelfAttributeTargets_TestName_ExpectNoAttributes() -> None:
   target = ast.parse( 'x = 1\n' ).body[ 0 ].targets[ 0 ]

   assert PythonInstanceAttributeCollector.self_attribute_targets( target ) == []


def Test_InstanceAttributeTargets_TestAssign_ExpectSelfAttributes() -> None:
   node = ast.parse( 'self.a = self.b = 1\n' ).body[ 0 ]

   assert _attrs( PythonInstanceAttributeCollector.instance_attribute_targets( node ) ) == [ 'a', 'b' ]


def Test_InstanceAttributeTargets_TestAnnotatedAndAugmentedAssign_ExpectSelfAttributes() -> None:
   annotated = ast.parse( 'self.a: int = 1\n' ).body[ 0 ]
   augmented = ast.parse( 'self.b += 1\n' ).body[ 0 ]

   assert _attrs( PythonInstanceAttributeCollector.instance_attribute_targets( annotated ) ) == [ 'a' ]
   assert _attrs( PythonInstanceAttributeCollector.instance_attribute_targets( augmented ) ) == [ 'b' ]


def Test_InstanceAttributeTargets_TestOtherStatement_ExpectNoAttributes() -> None:
   node = ast.parse( 'del self.a\n' ).body[ 0 ]

   assert PythonInstanceAttributeCollector.instance_attribute_targets( node ) == []


def Test_MethodInstanceAttributes_TestNestedBlocksAndFunction_ExpectSelfAttributes() -> None:
   method = ast.parse( 'def m( self ) -> None:\n   self.a = 1\n   if self.a:\n      self.b = 2\n\n   def inner() -> None:\n      self.c = 3\n' ).body[ 0 ]

   assert _attrs( PythonInstanceAttributeCollector.method_instance_attributes( method ) ) == [ 'a', 'b', 'c' ]


def Test_MethodInstanceAttributes_TestNestedClass_ExpectNestedClassSkipped() -> None:
   method = ast.parse( 'def m( self ) -> None:\n   self.a = 1\n\n   class Inner():\n      def n( self ) -> None:\n         self.b = 2\n' ).body[ 0 ]

   assert _attrs( PythonInstanceAttributeCollector.method_instance_attributes( method ) ) == [ 'a' ]
