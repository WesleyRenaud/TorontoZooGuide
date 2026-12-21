from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_unit_test_name_style import PythonUnitTestNameStyle


def _path( tmp_path: Path ) -> Path:
   return tmp_path / 'sample_tests.py'


def Test_CheckTestFunctionNames_TestValidNames_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'def Test_Thing_TestCase_ExpectResult() -> None:\n   pass\n\n\n@pytest.mark.parametrize( \'x\', [ 1 ] )\ndef Test_Thing( x: int ) -> None:\n   pass\n'

   assert PythonUnitTestNameStyle.check_test_function_names(
      _path( tmp_path ),
      ast.parse( source ) ) == []


def Test_CheckTestFunctionNames_TestAttributeParametrize_ExpectNoViolations( tmp_path: Path ) -> None:
   source = '@pytest.mark.parametrize\ndef Test_Thing( x: int ) -> None:\n   pass\n'

   assert PythonUnitTestNameStyle.check_test_function_names(
      _path( tmp_path ),
      ast.parse( source ) ) == []


def Test_CheckTestFunctionNames_TestNonTestDefinitions_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'def helper() -> None:\n   pass\n\n\nclass Sample():\n   pass\n'

   assert PythonUnitTestNameStyle.check_test_function_names(
      _path( tmp_path ),
      ast.parse( source ) ) == []


def Test_CheckTestFunctionNames_TestBadNames_ExpectNameViolations( tmp_path: Path ) -> None:
   source = 'def Test_BadName() -> None:\n   pass\n\n\ndef Test_Thing( x: int ) -> None:\n   pass\n'
   path = _path( tmp_path )

   assert PythonUnitTestNameStyle.check_test_function_names( path, ast.parse( source ) ) == [
      AppStringProvider.format(
         'lint.messages.pythonTestName',
         path=path.as_posix(),
         line=1,
         name='Test_BadName' ),
      AppStringProvider.format(
         'lint.messages.pythonTestName',
         path=path.as_posix(),
         line=5,
         name='Test_Thing' ),
   ]
