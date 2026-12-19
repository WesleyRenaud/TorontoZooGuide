from __future__ import annotations

import ast

from tools.lint.python_defined_class_field_collector import PythonDefinedClassFieldCollector


def _classes( source: str ) -> dict[ str, ast.ClassDef ]:
   return {
      node.name: node
      for node in ast.parse( source ).body
      if isinstance( node, ast.ClassDef )
   }


def Test_AssignedNameTargets_TestName_ExpectName() -> None:
   target = ast.parse( 'x = 1\n' ).body[ 0 ].targets[ 0 ]

   assert PythonDefinedClassFieldCollector.assigned_name_targets( target ) == { 'x' }


def Test_AssignedNameTargets_TestNestedTupleAndList_ExpectAllNames() -> None:
   target = ast.parse( '( a, [ b, c ] ) = values\n' ).body[ 0 ].targets[ 0 ]

   assert PythonDefinedClassFieldCollector.assigned_name_targets( target ) == { 'a', 'b', 'c' }


def Test_AssignedNameTargets_TestAttribute_ExpectNoNames() -> None:
   target = ast.parse( 'A.x = 1\n' ).body[ 0 ].targets[ 0 ]

   assert PythonDefinedClassFieldCollector.assigned_name_targets( target ) == set()


def Test_StatementFieldNames_TestAnnotatedName_ExpectName() -> None:
   item = ast.parse( 'x: int\n' ).body[ 0 ]

   assert PythonDefinedClassFieldCollector.statement_field_names( item ) == { 'x' }


def Test_StatementFieldNames_TestAnnotatedAttribute_ExpectNoNames() -> None:
   item = ast.parse( 'A.x: int = 1\n' ).body[ 0 ]

   assert PythonDefinedClassFieldCollector.statement_field_names( item ) == set()


def Test_StatementFieldNames_TestAssign_ExpectTargetNames() -> None:
   item = ast.parse( 'x = y = 1\n' ).body[ 0 ]

   assert PythonDefinedClassFieldCollector.statement_field_names( item ) == { 'x', 'y' }


def Test_StatementFieldNames_TestOtherStatement_ExpectNoNames() -> None:
   item = ast.parse( 'pass\n' ).body[ 0 ]

   assert PythonDefinedClassFieldCollector.statement_field_names( item ) == set()


def Test_ClassBodyFieldNames_TestMixedBody_ExpectFieldNames() -> None:
   classes = _classes( 'class A():\n   x: int\n   y = 1\n   z = 2\n\n\n   def m( self ) -> None:\n      pass\n' )

   assert PythonDefinedClassFieldCollector.class_body_field_names( classes[ 'A' ] ) == { 'x', 'y', 'z' }


def Test_BaseClassFields_TestNamedAndOtherBases_ExpectBaseFields() -> None:
   class_map = _classes( 'class A():\n   x: int\n\n\nclass B( A, object, mod.C ):\n   pass\n' )

   assert PythonDefinedClassFieldCollector.base_class_fields( class_map[ 'B' ], class_map, set() ) == { 'x' }


def Test_DefinedClassFields_TestInheritedChain_ExpectAllFields() -> None:
   class_map = _classes( 'class A():\n   x: int\n\n\nclass B( A ):\n   y = 1\n' )

   assert PythonDefinedClassFieldCollector.defined_class_fields( class_map[ 'B' ], class_map, set() ) == { 'x', 'y' }


def Test_DefinedClassFields_TestAlreadySeen_ExpectNoFields() -> None:
   class_map = _classes( 'class A():\n   x: int\n' )

   assert PythonDefinedClassFieldCollector.defined_class_fields( class_map[ 'A' ], class_map, { 'A' } ) == set()


def Test_DefinedClassFields_TestInheritanceCycle_ExpectFieldsWithoutRecursionError() -> None:
   class_map = _classes( 'class A( B ):\n   x: int\n\n\nclass B( A ):\n   y: int\n' )

   assert PythonDefinedClassFieldCollector.defined_class_fields( class_map[ 'A' ], class_map, set() ) == { 'x', 'y' }
