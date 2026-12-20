from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_method_spacing_style import PythonMethodSpacingStyle

FILE_NAME = 'sample.py'
TWO_BLANK_LINES = 2
ONE_BLANK_LINE = 1
TWO_BLANK_LINE_METHODS = 'class A():\n   def a( self ) -> None:\n      pass\n\n\n   def b( self ) -> None:\n      pass\n'
ONE_BLANK_LINE_METHODS = 'class A():\n   def a( self ) -> None:\n      pass\n\n   def b( self ) -> None:\n      pass\n'
DECORATED_METHOD = 'class A():\n   def a( self ) -> None:\n      pass\n\n\n   @staticmethod\n   def b() -> None:\n      pass\n'


def _check(
      tmp_path: Path,
      source: str,
      blank_lines_between_methods: int ) -> list[ HouseStyleViolation ]:
   path = tmp_path / FILE_NAME
   path.write_text( source )
   return PythonMethodSpacingStyle.check_file(
      path,
      source,
      ast.parse( source ),
      blank_lines_between_methods )


def Test_CheckFile_TestTwoBlankLines_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, TWO_BLANK_LINE_METHODS, TWO_BLANK_LINES ) == []


def Test_CheckFile_TestOneBlankLine_ExpectSpacingViolation( tmp_path: Path ) -> None:
   violations = _check( tmp_path, ONE_BLANK_LINE_METHODS, TWO_BLANK_LINES )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 5, 1, AppStringProvider.format(
         'lint.messages.methodSpacing',
         expected=TWO_BLANK_LINES,
         found=ONE_BLANK_LINE ) ),
   ]


def Test_CheckFile_TestConfiguredOneBlankLine_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, ONE_BLANK_LINE_METHODS, ONE_BLANK_LINE ) == []


def Test_CheckFile_TestDecoratedMethod_ExpectDecoratorCounted( tmp_path: Path ) -> None:
   assert _check( tmp_path, DECORATED_METHOD, TWO_BLANK_LINES ) == []


def Test_CheckFile_TestClassFieldRightAfterHeader_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, r'''class A():
   COUNT = 1
''', TWO_BLANK_LINES ) == []


def Test_CheckFile_TestClassMethodDecoratorRightAfterHeader_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, r'''class A():
   @classmethod
   def a( cls ) -> None:
      pass
''', TWO_BLANK_LINES ) == []


def Test_CheckFile_TestDocstringRightAfterHeader_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, r'''class A():
   """Docstring."""
''', TWO_BLANK_LINES ) == []


def Test_CheckFile_TestMultiLineClassHeader_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, r'''class A(
      B,
      C ):
   COUNT = 1
''', TWO_BLANK_LINES ) == []


def Test_CheckFile_TestOneBlankLineAfterClassHeader_ExpectClassHeaderSpacingViolation( tmp_path: Path ) -> None:
   violations = _check( tmp_path, r'''class A():

   COUNT = 1
''', TWO_BLANK_LINES )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 1, 1, AppStringProvider.format(
         'lint.messages.classHeaderSpacing',
         found=ONE_BLANK_LINE ) ),
   ]


def Test_CheckFile_TestTwoBlankLinesAfterClassHeader_ExpectClassHeaderSpacingViolation( tmp_path: Path ) -> None:
   violations = _check( tmp_path, r'''class A():


   def a( self ) -> None:
      pass
''', TWO_BLANK_LINES )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 1, 1, AppStringProvider.format(
         'lint.messages.classHeaderSpacing',
         found=TWO_BLANK_LINES ) ),
   ]


def Test_CheckFile_TestNestedClassWithBlankLineAfterHeader_ExpectClassHeaderSpacingViolation( tmp_path: Path ) -> None:
   violations = _check(
      tmp_path,
      r'''class A():
   class B():

      COUNT = 1
''',
      TWO_BLANK_LINES )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 2, 1, AppStringProvider.format(
         'lint.messages.classHeaderSpacing',
         found=ONE_BLANK_LINE ) ),
   ]


def Test_CheckFile_TestMultiLineClassHeaderWithBlankLine_ExpectClassHeaderSpacingViolation( tmp_path: Path ) -> None:
   violations = _check(
      tmp_path,
      r'''class A(
      B,
      C ):

   COUNT = 1
''',
      TWO_BLANK_LINES )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 3, 1, AppStringProvider.format(
         'lint.messages.classHeaderSpacing',
         found=ONE_BLANK_LINE ) ),
   ]
