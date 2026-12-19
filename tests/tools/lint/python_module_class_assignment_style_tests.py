from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_module_class_assignment_style import PythonModuleClassAssignmentStyle


def _outside_message( owner: str, name: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.assignOutsideMethod',
      owner=owner,
      name=name )


def Test_ModuleClassNames_TestMixedStatements_ExpectTopLevelClassNames() -> None:
   tree = ast.parse( 'class A():\n   pass\nx = 1\nclass B():\n   class C():\n      pass\n' )

   assert PythonModuleClassAssignmentStyle.module_class_names( tree ) == { 'A', 'B' }


def Test_AssignmentTargets_TestAssign_ExpectAllTargets() -> None:
   node = ast.parse( 'A.x = B.y = 1\n' ).body[ 0 ]

   assert [ ast.unparse( target ) for target in PythonModuleClassAssignmentStyle.assignment_targets( node ) ] == [ 'A.x', 'B.y' ]


def Test_AssignmentTargets_TestAnnotatedAssign_ExpectTarget() -> None:
   node = ast.parse( 'A.x: int = 1\n' ).body[ 0 ]

   assert [ ast.unparse( target ) for target in PythonModuleClassAssignmentStyle.assignment_targets( node ) ] == [ 'A.x' ]


def Test_AssignmentTargets_TestOtherStatement_ExpectNoTargets() -> None:
   node = ast.parse( 'print( 1 )\n' ).body[ 0 ]

   assert PythonModuleClassAssignmentStyle.assignment_targets( node ) == []


def Test_ClassAttributeTarget_TestModuleClassAttribute_ExpectAttribute() -> None:
   target = ast.parse( 'A.x = 1\n' ).body[ 0 ].targets[ 0 ]
   attribute = PythonModuleClassAssignmentStyle.class_attribute_target( target, { 'A' } )

   assert ast.unparse( attribute ) == 'A.x'


def Test_ClassAttributeTarget_TestName_ExpectNone() -> None:
   target = ast.parse( 'x = 1\n' ).body[ 0 ].targets[ 0 ]

   assert PythonModuleClassAssignmentStyle.class_attribute_target( target, { 'A' } ) == None


def Test_ClassAttributeTarget_TestNestedAttribute_ExpectNone() -> None:
   target = ast.parse( 'module.A.x = 1\n' ).body[ 0 ].targets[ 0 ]

   assert PythonModuleClassAssignmentStyle.class_attribute_target( target, { 'A' } ) == None


def Test_ClassAttributeTarget_TestUnknownOwner_ExpectNone() -> None:
   target = ast.parse( 'B.x = 1\n' ).body[ 0 ].targets[ 0 ]

   assert PythonModuleClassAssignmentStyle.class_attribute_target( target, { 'A' } ) == None


def Test_AssignmentViolations_TestClassAttribute_ExpectViolation( tmp_path: Path ) -> None:
   node = ast.parse( '\nA.x = 1\n' ).body[ 0 ]
   violations = PythonModuleClassAssignmentStyle.assignment_violations( tmp_path / 'sample.py', node, { 'A' } )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 2, 1, _outside_message( 'A', 'x' ) ),
   ]


def Test_AssignmentViolations_TestOtherTargets_ExpectNoViolations( tmp_path: Path ) -> None:
   node = ast.parse( 'x = B.y = 1\n' ).body[ 0 ]

   assert PythonModuleClassAssignmentStyle.assignment_violations( tmp_path / 'sample.py', node, { 'A' } ) == []


def Test_CheckModuleLevelClassAssignments_TestAssignAndAnnotatedAssign_ExpectViolations( tmp_path: Path ) -> None:
   tree = ast.parse( 'class A():\n   pass\n\n\nA.x = 1\nA.y: int = 2\n' )
   violations = PythonModuleClassAssignmentStyle.check_module_level_class_assignments( tmp_path / 'sample.py', tree )

   assert [ ( v.line, v.message ) for v in violations ] == [
      ( 5, _outside_message( 'A', 'x' ) ),
      ( 6, _outside_message( 'A', 'y' ) ),
   ]


def Test_CheckModuleLevelClassAssignments_TestNestedClassAndFunction_ExpectNoViolations( tmp_path: Path ) -> None:
   tree = ast.parse( 'class A():\n   pass\n\n\ndef f() -> None:\n   A.x = 1\n' )

   assert PythonModuleClassAssignmentStyle.check_module_level_class_assignments( tmp_path / 'sample.py', tree ) == []
