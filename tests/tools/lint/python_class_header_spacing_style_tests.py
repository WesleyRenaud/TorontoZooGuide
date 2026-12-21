from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.class_header_end_line import ClassHeaderEndLine
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_class_header_end_lines import PythonClassHeaderEndLines
from tools.lint.python_class_header_spacing_style import PythonClassHeaderSpacingStyle


def _first_class( source: str ) -> ast.ClassDef:
   node = ast.parse( source ).body[ 0 ]

   if isinstance( node, ast.ClassDef ):
      return node

   return ast.parse( 'class A:\n   pass\n' ).body[ 0 ]


def _check( source: str ) -> list[ HouseStyleViolation ]:
   violations: list[ HouseStyleViolation ] = []
   PythonClassHeaderSpacingStyle.check_class(
      Path( 'sample.py' ),
      source.splitlines(),
      _first_class( source ),
      PythonClassHeaderEndLines.get_header_end_lines( source ),
      violations )
   return violations


def _header_spacing_message( found: int ) -> str:
   return AppStringProvider.format(
      'lint.messages.classHeaderSpacing',
      found=found )


def Test_HasBlankLineGapAfterHeader_TestBodyOnNextLine_ExpectTrue() -> None:
   source = 'class A():\n   pass\n'

   assert PythonClassHeaderSpacingStyle.has_blank_line_gap_after_header(
      _first_class( source ),
      1 ) == True


def Test_HasBlankLineGapAfterHeader_TestBodyOnHeaderLine_ExpectFalse() -> None:
   source = 'class A(): pass\n'

   assert PythonClassHeaderSpacingStyle.has_blank_line_gap_after_header(
      _first_class( source ),
      1 ) == False


def Test_HasBlankLineGapAfterHeader_TestEmptyBody_ExpectFalse() -> None:
   node = ast.ClassDef(
      name='A',
      bases=[],
      keywords=[],
      body=[],
      decorator_list=[] )

   assert PythonClassHeaderSpacingStyle.has_blank_line_gap_after_header( node, 1 ) == False


def Test_HasBlankLineGapAfterHeader_TestUnknownHeaderEndLine_ExpectFalse() -> None:
   source = 'class A():\n\n   pass\n'

   assert PythonClassHeaderSpacingStyle.has_blank_line_gap_after_header(
      _first_class( source ),
      0 ) == False


def Test_CheckClass_TestBodyRightAfterHeader_ExpectNoViolations() -> None:
   assert _check( 'class A():\n   COUNT = 1\n' ) == []


def Test_CheckClass_TestDecoratorRightAfterHeader_ExpectNoViolations() -> None:
   assert _check( 'class A():\n   @classmethod\n   def a( cls ) -> None:\n      pass\n' ) == []


def Test_CheckClass_TestBodyOnHeaderLine_ExpectNoViolations() -> None:
   assert _check( 'class A(): COUNT = 1\n' ) == []


def Test_CheckClass_TestOneBlankLineAfterHeader_ExpectClassHeaderSpacingViolation() -> None:
   assert [ ( v.line, v.column, v.message ) for v in _check( 'class A():\n\n   COUNT = 1\n' ) ] == [
      ( 1, 1, _header_spacing_message( 1 ) ),
   ]


def Test_CheckClass_TestMultiLineHeaderWithBlankLine_ExpectViolationOnHeaderEndLine() -> None:
   assert [ ( v.line, v.column, v.message ) for v in _check( 'class A(\n      B,\n      C ):\n\n   COUNT = 1\n' ) ] == [
      ( 3, 1, _header_spacing_message( 1 ) ),
   ]


def Test_CheckClass_TestMissingHeaderEndLine_ExpectNoViolations() -> None:
   source = 'class A():\n\n   COUNT = 1\n'
   violations: list[ HouseStyleViolation ] = []
   header_end_lines: list[ ClassHeaderEndLine ] = []

   PythonClassHeaderSpacingStyle.check_class(
      Path( 'sample.py' ),
      source.splitlines(),
      _first_class( source ),
      header_end_lines,
      violations )

   assert violations == []
