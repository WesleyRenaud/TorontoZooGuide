from __future__ import annotations

import ast
from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.python_one_class_file_selection import PythonOneClassFileSelection
from tools.lint.python_one_class_per_file import PythonOneClassPerFile


def _write( root: Path, relative_path: str, source: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( source )
   return path


def _project( tmp_path: Path, monkeypatch: pytest.MonkeyPatch, config: str ) -> None:
   monkeypatch.setattr( PythonOneClassPerFile, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonLintPaths, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonOneClassFileSelection, 'ROOT', tmp_path )
   monkeypatch.setattr(
      PythonOneClassFileSelection,
      'SHARED_ENUMS_CATALOG_PATH',
      tmp_path / 'shared' / 'enums' / 'catalog.json' )
   _write( tmp_path, 'pyproject.toml', config )


def Test_GetDisplayPath_TestProjectFile_ExpectRelativePath() -> None:
   path = PythonOneClassPerFile.ROOT / 'api' / 'zoo.py'

   assert PythonOneClassPerFile.get_display_path( path ) == 'api/zoo.py'


def Test_LoadConfig_TestProjectConfig_ExpectOneClassSettings() -> None:
   assert 'tools/lint/**/*.py' in PythonOneClassPerFile.load_config()[ 'include' ]


def Test_Delegates_TestPublicHelpers_ExpectSameResultsAsModules( tmp_path: Path ) -> None:
   path = tmp_path / 'giant_panda.py'
   path.write_text( 'values = [ 1 ]\n\nfor value in values:\n   pass\n\n\nclass GiantPanda:\n   pass\n' )

   assert PythonOneClassPerFile.snake_to_pascal( 'giant_panda' ) == 'GiantPanda'
   assert PythonOneClassPerFile.is_excluded_path( path, [ '*.py' ] ) == True
   assert PythonOneClassPerFile.assigned_names( ast.parse( 'count = 1\n' ).body[ 0 ] ) == [ 'count' ]
   assert PythonOneClassPerFile.names_loaded_in( ast.parse( 'print( count )\n' ) ) == { 'print', 'count' }
   assert PythonOneClassPerFile.class_names( path ) == [ 'GiantPanda' ]
   assert PythonOneClassPerFile.check_file( path ) == []
   assert len( PythonOneClassPerFile.outside_class_violations( path ) ) == 2
   assert 'api/shared/enums/api_error_type.py' in PythonOneClassPerFile.load_shared_enum_python_modules()


def Test_IterPythonFiles_TestProjectFiles_ExpectLintModules() -> None:
   assert Path( PythonOneClassPerFile.ROOT / 'tools' / 'lint' / 'python_one_class_per_file.py' ) in PythonOneClassPerFile.iter_python_files( [ 'tools/lint/**/*.py' ] )


def Test_ClassNames_TestSyntaxError_ExpectValueError( tmp_path: Path ) -> None:
   path = tmp_path / 'sample.py'
   path.write_text( 'def broken( -> None:\n' )

   with pytest.raises( ValueError, match='sample.py: ' ):
      PythonOneClassPerFile.class_names( path )


def Test_Main_TestCleanProject_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonOneClassPerFile.main() == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestTemporaryProjectWithViolations_ExpectFailureAndReport(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project(
      tmp_path,
      monkeypatch,
      '[tool.tzg_python_one_class_per_file]\ninclude = [ \'api/**/*.py\' ]\nexclude = [ \'api/excluded.py\' ]\n' )
   _write( tmp_path, 'api/good_animal.py', 'class GoodAnimal:\n   pass\n' )
   _write( tmp_path, 'api/__init__.py', '' )
   _write( tmp_path, 'api/excluded.py', 'x = 1\n' )
   _write( tmp_path, 'api/two_classes.py', 'class TwoClasses:\n   pass\n\n\nclass Other:\n   pass\n' )
   _write( tmp_path, 'api/wrong_name.py', 'class Other:\n   pass\n' )
   _write( tmp_path, 'api/loop_only.py', 'for value in [ 1 ]:\n   pass\n' )
   _write( tmp_path, 'api/broken.py', 'def broken( -> None:\n' )

   assert PythonOneClassPerFile.main() == 1

   output = capsys.readouterr().out.splitlines()
   assert AppStringProvider.format(
      'lint.messages.oneClassMany',
      path='api/two_classes.py',
      count=2,
      names='TwoClasses, Other' ) in output
   assert AppStringProvider.format(
      'lint.messages.classNameMismatch',
      path='api/wrong_name.py',
      name='Other',
      expected='WrongName' ) in output
   assert AppStringProvider.format(
      'lint.messages.moduleForLoop',
      path='api/loop_only.py',
      line=1 ) in output
   assert AppStringProvider.format(
      'lint.messages.oneClassNone',
      path='api/loop_only.py',
      expected='LoopOnly' ) in output
   assert len( [ line for line in output if line.startswith( 'api/broken.py: ' ) ] ) == 2
   assert not any( line.startswith( 'api/excluded.py' ) for line in output )
   assert output[ -1 ] == AppStringProvider.format(
      'lint.messages.foundOneClassViolations',
      count=6 ).strip()


def Test_Main_TestSharedEnumModule_ExpectClassCheckSkipped(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project(
      tmp_path,
      monkeypatch,
      '[tool.tzg_python_one_class_per_file]\ninclude = [ \'api/**/*.py\' ]\n' )
   _write( tmp_path, 'shared/enums/catalog.json', '{ "enums": [ { "pythonModule": "api/colour.py" } ] }' )
   _write( tmp_path, 'api/colour.py', 'Colour = 1\n' )

   assert PythonOneClassPerFile.main() == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestMissingConfig_ExpectDefaultIncludes(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _project( tmp_path, monkeypatch, '' )
   _write( tmp_path, 'api/no_class.py', 'x = 1\n' )
   _write( tmp_path, 'tools/checks/check_sample.py', 'x = 1\n' )
   _write( tmp_path, 'tools/fix/fix_sample.py', 'x = 1\n' )
   _write( tmp_path, 'tools/lint/lint_sample.py', 'x = 1\n' )

   assert PythonOneClassPerFile.main() == 1
   assert capsys.readouterr().out.splitlines()[ -1 ] == AppStringProvider.format(
      'lint.messages.foundOneClassViolations',
      count=3 ).strip()


def Test_ReportViolations_TestNoViolations_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonOneClassPerFile.report_violations( [] ) == 0
   assert capsys.readouterr().out == ''
