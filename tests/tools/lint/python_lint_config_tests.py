from __future__ import annotations

from pathlib import Path

from tools.lint.python_lint_config import PythonLintConfig
from tools.lint.python_lint_paths import PythonLintPaths

STYLE_SECTION = 'tzg_python_style'
UNIT_TEST_SECTION = 'tzg_python_unit_tests'
MISSING_SECTION = 'tzg_missing_section'
SECTION_CONFIG = "[tool.tzg_python_style]\nexclude = [ 'scripts/*.py' ]\n"
EXCLUDED_PATTERN = 'scripts/*.py'
TWO_BLANK_LINES = 2


def _write_config( root: Path, contents: str ) -> None:
   ( root / PythonLintConfig.PYPROJECT_FILE_NAME ).write_text( contents )


def Test_LoadSection_TestProjectConfig_ExpectStyleSettings() -> None:
   result = PythonLintConfig.load_section( PythonLintPaths.ROOT, STYLE_SECTION )

   assert result[ 'blank_lines_between_methods' ] == TWO_BLANK_LINES
   assert result[ 'enforce_typing' ] == True


def Test_LoadSection_TestProjectConfig_ExpectUnitTestSettings() -> None:
   result = PythonLintConfig.load_section( PythonLintPaths.ROOT, UNIT_TEST_SECTION )

   assert 'include' in result


def Test_LoadSection_TestMissingConfigFile_ExpectEmptyConfig( tmp_path: Path ) -> None:
   result = PythonLintConfig.load_section( tmp_path, STYLE_SECTION )

   assert result == {}


def Test_LoadSection_TestMissingSection_ExpectEmptyConfig( tmp_path: Path ) -> None:
   _write_config( tmp_path, SECTION_CONFIG )

   result = PythonLintConfig.load_section( tmp_path, MISSING_SECTION )

   assert result == {}


def Test_LoadSection_TestPresentSection_ExpectSectionSettings( tmp_path: Path ) -> None:
   _write_config( tmp_path, SECTION_CONFIG )

   result = PythonLintConfig.load_section( tmp_path, STYLE_SECTION )

   assert result == { 'exclude': [ EXCLUDED_PATTERN ] }
