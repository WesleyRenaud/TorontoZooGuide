from __future__ import annotations

from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.enum_value_definition import EnumValueDefinition
from tools.lint.python_no_unused_enum_values import PythonNoUnusedEnumValues
from tools.lint.unused_enum_value_collector import UnusedEnumValueCollector


EAST_MEMBER_LINE = '   "EAST": "east"'


def _write( root: Path, relative_path: str, source: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( source )
   return path


def _unused_message( path: str, line: int, name: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.unusedClass',
      path=path,
      line=line,
      name=name )


def _write_shared_enum( root: Path, member_line: str ) -> None:
   _write(
      root,
      'shared/enums/catalog.json',
      '{\n   "enums": [\n      {\n         "id": "side",\n         "json": "side.json",\n         "pythonModule": "api/side.py",\n         "pythonClass": "Side"\n      }\n   ]\n}\n' )
   _write( root, 'shared/enums/side.json', '{\n' + member_line + '\n}\n' )
   _write( root, 'api/side.py', 'Side = object()\n' )


def Test_UnusedEnumValueMessage_TestMember_ExpectUnusedClassMessage() -> None:
   definition = EnumValueDefinition(
      PythonNoUnusedEnumValues.ROOT / 'shared' / 'enums' / 'side.json',
      2,
      'EAST',
      'east',
      [ 'Side' ] )

   assert PythonNoUnusedEnumValues.unused_enum_value_message( definition ) == _unused_message(
      'shared/enums/side.json',
      2,
      'EAST' )


def Test_CollectViolations_TestUnusedSharedMember_ExpectViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( UnusedEnumValueCollector, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonNoUnusedEnumValues, 'ROOT', tmp_path )
   _write_shared_enum( tmp_path, '   "EAST": "east",\n   "WEST": "west"' )
   _write( tmp_path, 'api/zoo.py', 'print( "WEST" )\n' )

   assert PythonNoUnusedEnumValues.collect_violations() == [
      _unused_message( 'shared/enums/side.json', 2, 'EAST' ),
   ]


def Test_CollectViolations_TestNamedSharedMember_ExpectNoViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( UnusedEnumValueCollector, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonNoUnusedEnumValues, 'ROOT', tmp_path )
   _write_shared_enum( tmp_path, EAST_MEMBER_LINE )
   _write( tmp_path, 'api/zoo.py', 'print( Side.EAST )\n' )

   assert PythonNoUnusedEnumValues.collect_violations() == []


def Test_CollectViolations_TestWalkedEnum_ExpectNoViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( UnusedEnumValueCollector, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonNoUnusedEnumValues, 'ROOT', tmp_path )
   _write(
      tmp_path,
      'api/side.py',
      'from enum import Enum\n\n\nclass Side( str, Enum ):\n   EAST = \'east\'\n' )
   _write( tmp_path, 'api/zoo.py', 'for side in Side:\n   print( side )\n' )
   _write( tmp_path, 'shared/enums/catalog.json', '{\n   "enums": []\n}\n' )

   assert PythonNoUnusedEnumValues.collect_violations() == []


def Test_CollectViolations_TestTestOnlyUse_ExpectViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( UnusedEnumValueCollector, 'ROOT', tmp_path )
   monkeypatch.setattr( PythonNoUnusedEnumValues, 'ROOT', tmp_path )
   _write_shared_enum( tmp_path, EAST_MEMBER_LINE )
   _write( tmp_path, 'tests/zoo_tests.py', 'print( Side.EAST )\n' )

   assert PythonNoUnusedEnumValues.collect_violations() == [
      _unused_message( 'shared/enums/side.json', 2, 'EAST' ),
   ]


def Test_ReportViolations_TestNoViolations_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNoUnusedEnumValues.report_violations( [] ) == 0
   assert capsys.readouterr().out == ''


def Test_ReportViolations_TestViolations_ExpectFailureAndReport(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNoUnusedEnumValues.report_violations( [ 'first', 'second' ] ) == 1
   assert capsys.readouterr().out.splitlines() == [
      'first',
      'second',
      '',
      AppStringProvider.format(
         'lint.messages.foundUnusedEnumValues',
         count=2 ).strip(),
   ]


def Test_Main_TestProject_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNoUnusedEnumValues.main() == 0
   assert capsys.readouterr().out == ''
