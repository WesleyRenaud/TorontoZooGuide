from __future__ import annotations

import ast

from tools.lint.python_unit_test_decorators import PythonUnitTestDecorators


def _function( source: str ) -> ast.FunctionDef:
   node = ast.parse( source ).body[ -1 ]
   return node


def Test_HasDecorator_TestCallDecorator_ExpectTrue() -> None:
   node = _function( '@pytest.mark.parametrize( \'x\', [ 1 ] )\ndef Test_Thing( x: int ) -> None:\n   pass\n' )

   assert PythonUnitTestDecorators.has_decorator( node, 'parametrize' ) == True


def Test_HasDecorator_TestAttributeDecorator_ExpectTrue() -> None:
   node = _function( '@pytest.mark.parametrize\ndef Test_Thing( x: int ) -> None:\n   pass\n' )

   assert PythonUnitTestDecorators.has_decorator( node, 'parametrize' ) == True


def Test_HasDecorator_TestFixtureDecorator_ExpectTrue() -> None:
   node = _function( '@pytest.fixture\ndef sample() -> None:\n   pass\n' )

   assert PythonUnitTestDecorators.has_decorator( node, 'fixture' ) == True


def Test_HasDecorator_TestOtherAttributeDecorator_ExpectFalse() -> None:
   node = _function( '@pytest.fixture\ndef sample() -> None:\n   pass\n' )

   assert PythonUnitTestDecorators.has_decorator( node, 'parametrize' ) == False


def Test_HasDecorator_TestOtherCallDecorator_ExpectFalse() -> None:
   node = _function( '@pytest.mark.skipif( True )\ndef Test_Thing() -> None:\n   pass\n' )

   assert PythonUnitTestDecorators.has_decorator( node, 'parametrize' ) == False


def Test_HasDecorator_TestPlainNameDecorator_ExpectFalse() -> None:
   node = _function( '@fixture\ndef sample() -> None:\n   pass\n' )

   assert PythonUnitTestDecorators.has_decorator( node, 'fixture' ) == False


def Test_HasDecorator_TestNoDecorator_ExpectFalse() -> None:
   node = _function( 'def Test_Thing_TestCase_ExpectResult() -> None:\n   pass\n' )

   assert PythonUnitTestDecorators.has_decorator( node, 'parametrize' ) == False
