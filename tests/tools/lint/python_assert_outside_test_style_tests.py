from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_assert_outside_test_style import PythonAssertOutsideTestStyle


def _check( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   return PythonAssertOutsideTestStyle.check_file(
      tmp_path / 'sample.py',
      ast.parse( source ) )


def _assert_outside_test() -> str:
   return AppStringProvider.format( 'lint.messages.assertOutsideTest' )


def Test_IsTestDefinition_TestTestNames_ExpectTrue() -> None:
   assert PythonAssertOutsideTestStyle.is_test_definition( ast.parse( 'def Test_A_TestB_ExpectC() -> None:\n   pass\n' ).body[ 0 ] )
   assert PythonAssertOutsideTestStyle.is_test_definition( ast.parse( 'async def test_sample() -> None:\n   pass\n' ).body[ 0 ] )


def Test_IsTestDefinition_TestHelperAndClass_ExpectFalse() -> None:
   assert not PythonAssertOutsideTestStyle.is_test_definition( ast.parse( 'def _keeper() -> None:\n   pass\n' ).body[ 0 ] )
   assert not PythonAssertOutsideTestStyle.is_test_definition( ast.parse( 'class Test_Sample():\n   pass\n' ).body[ 0 ] )


def Test_CheckFile_TestAssertsInTests_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'def Test_A_TestB_ExpectC() -> None:\n   assert True\n\n\nasync def test_sample() -> None:\n   assert True\n\n\nclass Sample():\n   def Test_Method_TestB_ExpectC( self ) -> None:\n      assert True\n'

   assert _check( tmp_path, source ) == []


def Test_CheckFile_TestAssertInHelper_ExpectViolation( tmp_path: Path ) -> None:
   source = 'def _keeper( value: int | None ) -> int:\n   assert value is not None\n   return value\n'

   assert _check( tmp_path, source ) == [
      HouseStyleViolation(
         ( tmp_path / 'sample.py' ).as_posix(),
         2,
         4,
         _assert_outside_test() ),
   ]


def Test_CheckFile_TestAssertInHelperMethod_ExpectViolation( tmp_path: Path ) -> None:
   source = 'class Sample():\n   def helper( self ) -> None:\n      assert True\n'

   assert [ ( v.line, v.column ) for v in _check( tmp_path, source ) ] == [ ( 3, 7 ) ]


def Test_CheckFile_TestAssertInNestedHelper_ExpectViolation( tmp_path: Path ) -> None:
   source = 'def Test_A_TestB_ExpectC() -> None:\n   def helper() -> None:\n      assert True\n'

   assert [ v.line for v in _check( tmp_path, source ) ] == [ 3 ]


def Test_CheckFile_TestModuleAndClassLevelAsserts_ExpectViolations( tmp_path: Path ) -> None:
   source = 'assert True\n\n\nclass Sample():\n   assert True\n'

   assert [ v.line for v in _check( tmp_path, source ) ] == [ 1, 5 ]


def Test_CheckFile_TestNestedTestInsideHelper_ExpectNoViolation( tmp_path: Path ) -> None:
   source = 'def _build() -> None:\n   def Test_A_TestB_ExpectC() -> None:\n      assert True\n'

   assert _check( tmp_path, source ) == []
