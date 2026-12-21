from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_unit_test_spacing_style import PythonUnitTestSpacingStyle


def _path( tmp_path: Path ) -> Path:
   return tmp_path / 'sample_tests.py'


def Test_CheckTestSpacing_TestTwoBlankLines_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n'

   assert PythonUnitTestSpacingStyle.check_test_spacing(
      _path( tmp_path ),
      source,
      ast.parse( source ) ) == []


def Test_CheckTestSpacing_TestDecoratedTest_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\n@pytest.mark.parametrize( \'x\', [ 1 ] )\ndef Test_D_TestE_ExpectF( x: int ) -> None:\n   pass\n'

   assert PythonUnitTestSpacingStyle.check_test_spacing(
      _path( tmp_path ),
      source,
      ast.parse( source ) ) == []


def Test_CheckTestSpacing_TestOneBlankLine_ExpectSpacingViolation( tmp_path: Path ) -> None:
   source = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n'
   path = _path( tmp_path )

   assert PythonUnitTestSpacingStyle.check_test_spacing(
      path,
      source,
      ast.parse( source ) ) == [
      AppStringProvider.format(
         'lint.messages.blankLinesBetweenTests',
         path=path.as_posix(),
         line=4,
         count=1 ),
   ]
