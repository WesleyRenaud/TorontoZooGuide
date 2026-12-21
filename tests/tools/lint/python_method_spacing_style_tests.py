from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_method_spacing_style import PythonMethodSpacingStyle


def _check(
      source: str,
      blank_lines_between_methods: int ) -> list[ HouseStyleViolation ]:
   return PythonMethodSpacingStyle.check_file(
      Path( 'sample.py' ),
      source,
      ast.parse( source ),
      blank_lines_between_methods )


def _method_spacing_message( expected: int, found: int ) -> str:
   return AppStringProvider.format(
      'lint.messages.methodSpacing',
      expected=expected,
      found=found )


def _header_spacing_message( found: int ) -> str:
   return AppStringProvider.format(
      'lint.messages.classHeaderSpacing',
      found=found )


def Test_ClassMethods_TestMixedBody_ExpectOnlyMethods() -> None:
   node = ast.parse( 'class A():\n   COUNT = 1\n\n\n   def a( self ) -> None:\n      pass\n\n\n   async def b( self ) -> None:\n      pass\n' ).body[ 0 ]

   assert [ method.name for method in PythonMethodSpacingStyle.class_methods( node ) ] == [
      'a',
      'b',
   ]


def Test_CheckFile_TestTwoBlankLines_ExpectNoViolations() -> None:
   assert _check( 'class A():\n   def a( self ) -> None:\n      pass\n\n\n   def b( self ) -> None:\n      pass\n', 2 ) == []


def Test_CheckFile_TestOneBlankLine_ExpectSpacingViolation() -> None:
   assert _check( 'class A():\n   def a( self ) -> None:\n      pass\n\n   def b( self ) -> None:\n      pass\n', 2 ) == [
      HouseStyleViolation( 'sample.py', 5, 1, _method_spacing_message( 2, 1 ) ),
   ]


def Test_CheckFile_TestConfiguredOneBlankLine_ExpectNoViolations() -> None:
   assert _check( 'class A():\n   def a( self ) -> None:\n      pass\n\n   def b( self ) -> None:\n      pass\n', 1 ) == []


def Test_CheckFile_TestDecoratedMethod_ExpectDecoratorCounted() -> None:
   assert _check( 'class A():\n   def a( self ) -> None:\n      pass\n\n\n   @staticmethod\n   def b() -> None:\n      pass\n', 2 ) == []


def Test_CheckFile_TestAsyncMethods_ExpectSpacingViolation() -> None:
   assert _check( 'class A():\n   async def a( self ) -> None:\n      pass\n   async def b( self ) -> None:\n      pass\n', 2 ) == [
      HouseStyleViolation( 'sample.py', 4, 1, _method_spacing_message( 2, 0 ) ),
   ]


def Test_CheckFile_TestModuleLevelFunctions_ExpectNoViolations() -> None:
   assert _check( 'def a() -> None:\n   pass\ndef b() -> None:\n   pass\n', 2 ) == []


def Test_CheckFile_TestClassFieldRightAfterHeader_ExpectNoViolations() -> None:
   assert _check( 'class A():\n   COUNT = 1\n', 2 ) == []


def Test_CheckFile_TestClassMethodDecoratorRightAfterHeader_ExpectNoViolations() -> None:
   assert _check( 'class A():\n   @classmethod\n   def a( cls ) -> None:\n      pass\n', 2 ) == []


def Test_CheckFile_TestDocstringRightAfterHeader_ExpectNoViolations() -> None:
   assert _check( 'class A():\n   """Docstring."""\n', 2 ) == []


def Test_CheckFile_TestMultiLineClassHeader_ExpectNoViolations() -> None:
   assert _check( 'class A(\n      B,\n      C ):\n   COUNT = 1\n', 2 ) == []


def Test_CheckFile_TestOneBlankLineAfterClassHeader_ExpectClassHeaderSpacingViolation() -> None:
   assert _check( 'class A():\n\n   COUNT = 1\n', 2 ) == [
      HouseStyleViolation( 'sample.py', 1, 1, _header_spacing_message( 1 ) ),
   ]


def Test_CheckFile_TestTwoBlankLinesAfterClassHeader_ExpectClassHeaderSpacingViolation() -> None:
   assert _check( 'class A():\n\n\n   def a( self ) -> None:\n      pass\n', 2 ) == [
      HouseStyleViolation( 'sample.py', 1, 1, _header_spacing_message( 2 ) ),
   ]


def Test_CheckFile_TestNestedClassWithBlankLineAfterHeader_ExpectClassHeaderSpacingViolation() -> None:
   assert _check( 'class A():\n   class B():\n\n      COUNT = 1\n', 2 ) == [
      HouseStyleViolation( 'sample.py', 2, 1, _header_spacing_message( 1 ) ),
   ]


def Test_CheckFile_TestMultiLineClassHeaderWithBlankLine_ExpectClassHeaderSpacingViolation() -> None:
   assert _check( 'class A(\n      B,\n      C ):\n\n   COUNT = 1\n', 2 ) == [
      HouseStyleViolation( 'sample.py', 3, 1, _header_spacing_message( 1 ) ),
   ]


def Test_CheckFile_TestHeaderAndMethodSpacingViolations_ExpectHeaderViolationFirst() -> None:
   assert _check( 'class A():\n\n   def a( self ) -> None:\n      pass\n\n   def b( self ) -> None:\n      pass\n', 2 ) == [
      HouseStyleViolation( 'sample.py', 1, 1, _header_spacing_message( 1 ) ),
      HouseStyleViolation( 'sample.py', 6, 1, _method_spacing_message( 2, 1 ) ),
   ]
