from __future__ import annotations

import ast
from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.python_class_file_name_style import PythonClassFileNameStyle
from tools.lint.python_lint_paths import PythonLintPaths


def _write( tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, source: str ) -> Path:
   monkeypatch.setattr( PythonLintPaths, 'ROOT', tmp_path )
   path = tmp_path / name
   path.write_text( source )
   return path


def Test_SnakeToPascal_TestSnakeCaseStem_ExpectPascalCase() -> None:
   assert PythonClassFileNameStyle.snake_to_pascal( 'giant_panda_card' ) == 'GiantPandaCard'


def Test_SnakeToPascal_TestSingleWordStem_ExpectCapitalizedWord() -> None:
   assert PythonClassFileNameStyle.snake_to_pascal( 'animal' ) == 'Animal'


def Test_ParseModule_TestValidSource_ExpectModule(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'sample.py', 'class Sample:\n   pass\n' )

   assert isinstance( PythonClassFileNameStyle.parse_module( path ), ast.Module )


def Test_ParseModule_TestSyntaxError_ExpectValueError(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'sample.py', 'def broken( -> None:\n' )

   with pytest.raises( ValueError, match='sample.py: ' ):
      PythonClassFileNameStyle.parse_module( path )


def Test_ClassNames_TestMixedStatements_ExpectTopLevelClassesOnly() -> None:
   tree = ast.parse( 'class First:\n   class Inner:\n      pass\ndef f() -> None:\n   pass\nclass Second:\n   pass\n' )

   assert PythonClassFileNameStyle.class_names( tree ) == [ 'First', 'Second' ]


def Test_ClassCountViolation_TestNoClasses_ExpectNoneViolation() -> None:
   assert PythonClassFileNameStyle.class_count_violation( 'sample.py', 'Sample', [] ) == AppStringProvider.format(
      'lint.messages.oneClassNone',
      path='sample.py',
      expected='Sample' )


def Test_ClassCountViolation_TestTwoClasses_ExpectManyViolation() -> None:
   assert PythonClassFileNameStyle.class_count_violation(
      'sample.py',
      'Sample',
      [ 'Sample', 'Other' ] ) == AppStringProvider.format(
      'lint.messages.oneClassMany',
      path='sample.py',
      count=2,
      names='Sample, Other' )


def Test_ClassCountViolation_TestOneClass_ExpectNoViolation() -> None:
   assert PythonClassFileNameStyle.class_count_violation( 'sample.py', 'Sample', [ 'Other' ] ) == None


def Test_ClassNameViolations_TestNoClasses_ExpectNoneViolation() -> None:
   assert PythonClassFileNameStyle.class_name_violations( 'sample.py', 'Sample', [] ) == [
      AppStringProvider.format(
         'lint.messages.oneClassNone',
         path='sample.py',
         expected='Sample' ),
   ]


def Test_ClassNameViolations_TestMatchingClass_ExpectNoViolations() -> None:
   assert PythonClassFileNameStyle.class_name_violations( 'sample.py', 'Sample', [ 'Sample' ] ) == []


def Test_ClassNameViolations_TestMismatchedClass_ExpectMismatchViolation() -> None:
   assert PythonClassFileNameStyle.class_name_violations( 'sample.py', 'Sample', [ 'Other' ] ) == [
      AppStringProvider.format(
         'lint.messages.classNameMismatch',
         path='sample.py',
         name='Other',
         expected='Sample' ),
   ]


def Test_CheckFile_TestMatchingClass_ExpectNoViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'giant_panda.py', 'class GiantPanda:\n   pass\n' )

   assert PythonClassFileNameStyle.check_file( path ) == []


def Test_CheckFile_TestTwoClasses_ExpectManyViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'sample.py', 'class Sample:\n   pass\n\n\nclass Other:\n   pass\n' )

   assert PythonClassFileNameStyle.check_file( path ) == [
      AppStringProvider.format(
         'lint.messages.oneClassMany',
         path='sample.py',
         count=2,
         names=', '.join( [ 'Sample', 'Other' ] ) ),
   ]


def Test_CheckFile_TestFunctionOnly_ExpectNoneViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'sample.py', 'def helper() -> None:\n   pass\n' )

   assert PythonClassFileNameStyle.check_file( path ) == [
      AppStringProvider.format(
         'lint.messages.oneClassNone',
         path='sample.py',
         expected='Sample' ),
   ]


def Test_CheckFile_TestSyntaxError_ExpectValueError(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'sample.py', 'def broken( -> None:\n' )

   with pytest.raises( ValueError ) as error:
      PythonClassFileNameStyle.check_file( path )

   assert str( error.value ).startswith( PythonClassFileNameStyle.get_display_path( path ) )
