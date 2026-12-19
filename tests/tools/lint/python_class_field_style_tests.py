from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_class_field_style import PythonClassFieldStyle


def _check( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   path = tmp_path / 'sample.py'
   path.write_text( source )
   return PythonClassFieldStyle.check_file( path, ast.parse( source ) )


def _define_before_assign( name: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.defineBeforeAssign',
      name=name )


def Test_CheckFile_TestUndeclaredField_ExpectOneViolation( tmp_path: Path ) -> None:
   violations = _check( tmp_path, 'class A():\n   def __init__( self ) -> None:\n      self.x = 1\n      self.x = 2\n' )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 3, 7, _define_before_assign( 'x' ) ),
   ]


def Test_CheckFile_TestDeclaredField_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'class A():\n   x: int\n\n\n   def __init__( self ) -> None:\n      self.x = 1\n' ) == []


def Test_CheckFile_TestInheritedField_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'class A():\n   X: int\n\n\nclass B( A ):\n   def m( self ) -> None:\n      self.X = 1\n' ) == []


def Test_CheckFile_TestAssignmentOutsideMethod_ExpectViolation( tmp_path: Path ) -> None:
   violations = _check( tmp_path, 'class A():\n   pass\n\n\nA.q = 3\n' )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 5, 1, AppStringProvider.format(
         'lint.messages.assignOutsideMethod',
         owner='A',
         name='q' ) ),
   ]


def Test_CheckFile_TestOutsideAndUndeclared_ExpectOutsideFirst( tmp_path: Path ) -> None:
   violations = _check( tmp_path, 'class A():\n   def m( self ) -> None:\n      self.x = 1\n\n\nA.q = 3\n' )

   assert [ v.line for v in violations ] == [ 6, 3 ]
