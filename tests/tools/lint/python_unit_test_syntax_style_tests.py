from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_unit_test_syntax_style import PythonUnitTestSyntaxStyle

FILE_NAME = 'sample_tests.py'
CLEAN = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n'
TRY_BLOCKS = 'def Test_A_TestB_ExpectC() -> None:\n   try:\n      pass\n   except Exception:\n      pass\n\n\ndef helper() -> None:\n   try:\n      pass\n   finally:\n      pass\n'
NESTED = 'def Test_A_TestB_ExpectC() -> None:\n   class Inner():\n      def method( self ) -> None:\n         pass\n\n   def nested() -> None:\n      class Deeper():\n         pass\n\n\ndef helper() -> None:\n   class NotChecked():\n      pass\n'


def _path( tmp_path: Path ) -> Path:
   return tmp_path / FILE_NAME


def _check( tmp_path: Path, source: str, check_nested_definitions: bool ) -> list[ str ]:
   return PythonUnitTestSyntaxStyle.check_test_syntax(
      _path( tmp_path ),
      ast.parse( source ),
      check_nested_definitions=check_nested_definitions )


def Test_CheckTestSyntax_TestCleanSource_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, CLEAN, True ) == []


def Test_CheckTestSyntax_TestTryBlocks_ExpectTryViolations( tmp_path: Path ) -> None:
   path = _path( tmp_path ).as_posix()

   assert _check( tmp_path, TRY_BLOCKS, True ) == [
      AppStringProvider.format(
         'lint.messages.noTryBlocks',
         path=path,
         line=2 ),
      AppStringProvider.format(
         'lint.messages.noTryBlocks',
         path=path,
         line=9 ),
   ]


def Test_CheckTestSyntax_TestNestedDefinitions_ExpectNestedViolations( tmp_path: Path ) -> None:
   path = _path( tmp_path ).as_posix()

   assert _check( tmp_path, NESTED, True ) == [
      AppStringProvider.format(
         'lint.messages.noNestedClass',
         path=path,
         line=2,
         name='Inner',
         testName='Test_A_TestB_ExpectC' ),
      AppStringProvider.format(
         'lint.messages.noNestedMethod',
         path=path,
         line=3,
         name='method',
         testName='Test_A_TestB_ExpectC' ),
      AppStringProvider.format(
         'lint.messages.noNestedClass',
         path=path,
         line=7,
         name='Deeper',
         testName='Test_A_TestB_ExpectC' ),
   ]


def Test_CheckTestSyntax_TestNestedChecksDisabled_ExpectNoNestedViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, NESTED, False ) == []
