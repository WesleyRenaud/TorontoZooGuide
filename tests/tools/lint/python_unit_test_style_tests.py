from __future__ import annotations

from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_unit_test_style import PythonUnitTestStyle

CONFIG = '[tool.tzg_python_unit_tests]\ninclude = [ \'tests/tools/**/*.py\' ]\nexclude = []\n'
OTHER_CONFIG = '[tool.something_else]\ninclude = []\n'
CACHE_DIRECTORY = '__pycache__'
EXCLUDED_PATTERN = 'tests/api/api_test_support/**'
PHRASE = ' '.join( [ 'Repeated', 'phrase', 'here' ] )
CLEAN_TEST = 'def Test_Sample_TestCase_ExpectResult() -> None:\n   pass\n'
BAD_NAME_TEST = 'def Test_BadName() -> None:\n   pass\n'
REPEATED_TEST = f"def Test_Sample_TestCase_ExpectResult() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n"
FIXED_TEST = f"REPEATED_PHRASE_HERE = '{ PHRASE }'\n\n" + 'def Test_Sample_TestCase_ExpectResult() -> None:\n   a = REPEATED_PHRASE_HERE\n   b = REPEATED_PHRASE_HERE\n'
BROKEN_SCRIPT = 'def broken( -> None:\n'
TRY_SCRIPT = 'def helper() -> None:\n   try:\n      pass\n   except Exception:\n      pass\n'


def _write( root: Path, relative_path: str, source: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( source )
   return path


def _use_root( tmp_path: Path, monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonUnitTestStyle, 'ROOT', tmp_path )
   monkeypatch.setattr( HouseStyleViolationReporter, 'ROOT', tmp_path )


def _project( tmp_path: Path, monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )
   _write( tmp_path, 'api/sample.py', '' )


def Test_GetDisplayPath_TestProjectFile_ExpectRelativePath() -> None:
   path = PythonUnitTestStyle.ROOT / 'tests' / 'api' / 'sample_tests.py'

   assert PythonUnitTestStyle.get_display_path( path ) == 'tests/api/sample_tests.py'


def Test_GetDisplayPath_TestOutsideFile_ExpectAbsolutePath() -> None:
   path = Path( '/elsewhere/sample_tests.py' )

   assert PythonUnitTestStyle.get_display_path( path ) == '/elsewhere/sample_tests.py'


def Test_LoadConfig_TestProjectConfig_ExpectUnitTestSettings() -> None:
   config = PythonUnitTestStyle.load_config()

   assert 'tests/api/**/*.py' in config[ 'include' ]
   assert 'tests/tools/**/*.py' in config[ 'include' ]


def Test_LoadConfig_TestMissingConfigFile_ExpectEmptyConfig(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )

   assert PythonUnitTestStyle.load_config() == {}


def Test_LoadConfig_TestConfigWithoutSection_ExpectEmptyConfig(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )
   _write( tmp_path, 'pyproject.toml', OTHER_CONFIG )

   assert PythonUnitTestStyle.load_config() == {}


def Test_LoadConfig_TestConfigSection_ExpectSectionSettings(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )
   _write( tmp_path, 'pyproject.toml', CONFIG )

   assert PythonUnitTestStyle.load_config() == {
      'include': [ 'tests/tools/**/*.py' ],
      'exclude': [],
   }


def Test_IsExcludedPath_TestCacheDirectory_ExpectExcluded() -> None:
   path = PythonUnitTestStyle.ROOT / 'tests' / CACHE_DIRECTORY / 'sample_tests.py'

   assert PythonUnitTestStyle.is_excluded_path( path, [] ) == True


def Test_IsExcludedPath_TestMatchingPattern_ExpectExcluded() -> None:
   path = PythonUnitTestStyle.ROOT / 'tests' / 'api' / 'api_test_support' / 'sample.py'

   assert PythonUnitTestStyle.is_excluded_path( path, [ EXCLUDED_PATTERN ] ) == True


def Test_IsExcludedPath_TestTestFile_ExpectNotExcluded() -> None:
   path = PythonUnitTestStyle.ROOT / 'tests' / 'api' / 'sample_tests.py'

   assert PythonUnitTestStyle.is_excluded_path( path, [ EXCLUDED_PATTERN ] ) == False


def Test_IterTestFiles_TestMatchingFiles_ExpectSortedPaths(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _use_root( tmp_path, monkeypatch )
   second = _write( tmp_path, 'tests/api/b_tests.py', '' )
   first = _write( tmp_path, 'tests/api/a_tests.py', '' )
   _write( tmp_path, 'tests/api/notes.txt', '' )

   assert PythonUnitTestStyle.iter_test_files( [ 'tests/**/*.py' ] ) == [ first, second ]


def Test_Main_TestCleanProject_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonUnitTestStyle.main() == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestCleanTemporaryProject_ExpectSuccess(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project( tmp_path, monkeypatch )
   _write( tmp_path, 'tests/api/sample_tests.py', CLEAN_TEST )

   assert PythonUnitTestStyle.main() == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestBadTestName_ExpectFailureAndReport(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project( tmp_path, monkeypatch )
   _write( tmp_path, 'tests/api/sample_tests.py', BAD_NAME_TEST )

   assert PythonUnitTestStyle.main() == 1

   output = capsys.readouterr().out
   assert AppStringProvider.format(
      'lint.messages.pythonTestName',
      path='tests/api/sample_tests.py',
      line=1,
      name='Test_BadName' ) in output
   assert AppStringProvider.format(
      'lint.messages.foundUnitTestViolations',
      count=1 ) in output


def Test_Main_TestSyntaxError_ExpectSyntaxErrorReported(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project( tmp_path, monkeypatch )
   _write( tmp_path, 'tests/scripts/broken.py', BROKEN_SCRIPT )

   assert PythonUnitTestStyle.main() == 1
   assert 'tests/scripts/broken.py: ' in capsys.readouterr().out


def Test_Main_TestTryBlockInScriptTest_ExpectTryViolation(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project( tmp_path, monkeypatch )
   _write( tmp_path, 'tests/scripts/helper.py', TRY_SCRIPT )

   assert PythonUnitTestStyle.main() == 1
   assert AppStringProvider.format(
      'lint.messages.noTryBlocks',
      path='tests/scripts/helper.py',
      line=2 ) in capsys.readouterr().out


def Test_Main_TestFixDisabled_ExpectRepeatedLiteralUnchanged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project( tmp_path, monkeypatch )
   path = _write( tmp_path, 'tests/api/sample_tests.py', REPEATED_TEST )
   monkeypatch.setattr( PythonUnitTestStyle, 'SHOULD_FIX', False )

   assert PythonUnitTestStyle.main() == 1
   assert path.read_text() == REPEATED_TEST


def Test_Main_TestFixEnabled_ExpectRepeatedLiteralFixed(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project( tmp_path, monkeypatch )
   path = _write( tmp_path, 'tests/api/sample_tests.py', REPEATED_TEST )
   monkeypatch.setattr( PythonUnitTestStyle, 'SHOULD_FIX', True )

   assert PythonUnitTestStyle.main() == 0
   assert path.read_text() == FIXED_TEST
