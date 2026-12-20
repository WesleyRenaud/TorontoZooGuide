from __future__ import annotations

import ast
from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.python_namespace_file_selection import PythonNamespaceFileSelection
from tools.lint.python_namespace_import_style import PythonNamespaceImportStyle


def _write( tmp_path: Path, monkeypatch: pytest.MonkeyPatch, source: str ) -> Path:
   monkeypatch.setattr( PythonNamespaceFileSelection, 'ROOT', tmp_path )
   path = tmp_path / 'sample.py'
   path.write_text( source )
   return path


def _namespace_import( line: int, name: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.namespaceImport',
      path='sample.py',
      line=line,
      name=name,
      module='paths',
      className='Paths' )


def Test_IsModuleLevelReexport_TestSameNameAttribute_ExpectReexport() -> None:
   node = ast.parse( 'get_path = Paths.get_path\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.is_module_level_reexport( node ) == True


def Test_IsModuleLevelReexport_TestTupleTargetBeforeMatch_ExpectReexport() -> None:
   node = ast.parse( 'x, y = get_path = Paths.get_path\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.is_module_level_reexport( node ) == True


def Test_IsModuleLevelReexport_TestDifferentName_ExpectNotReexport() -> None:
   node = ast.parse( 'fetch_path = Paths.get_path\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.is_module_level_reexport( node ) == False


def Test_IsModuleLevelReexport_TestNestedAttribute_ExpectNotReexport() -> None:
   node = ast.parse( 'get_path = api.Paths.get_path\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.is_module_level_reexport( node ) == False


def Test_IsModuleLevelReexport_TestNameValue_ExpectNotReexport() -> None:
   node = ast.parse( 'get_path = other\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.is_module_level_reexport( node ) == False


def Test_IsModuleLevelReexport_TestOtherStatement_ExpectNotReexport() -> None:
   node = ast.parse( 'get_path: object = Paths.get_path\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.is_module_level_reexport( node ) == False


def Test_ImportModuleStem_TestDottedModule_ExpectLastPart() -> None:
   assert PythonNamespaceImportStyle.import_module_stem( 'api.shared.paths' ) == 'paths'


def Test_ImportModuleStem_TestMissingModule_ExpectNone() -> None:
   assert PythonNamespaceImportStyle.import_module_stem( None ) == None


def Test_ImportViolations_TestNamespaceMemberImports_ExpectViolations() -> None:
   node = ast.parse( 'from api.paths import Paths, get_path, DATA_ROOT\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.import_violations( node, 'sample.py', { 'paths': 'Paths' } ) == [
      _namespace_import( 1, 'get_path' ),
      _namespace_import( 1, 'DATA_ROOT' ),
   ]


def Test_ImportViolations_TestNamespaceClassImport_ExpectNoViolations() -> None:
   node = ast.parse( 'from api.paths import Paths\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.import_violations( node, 'sample.py', { 'paths': 'Paths' } ) == []


def Test_ImportViolations_TestOtherModule_ExpectNoViolations() -> None:
   node = ast.parse( 'from api.zoo import Zoo\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.import_violations( node, 'sample.py', { 'paths': 'Paths' } ) == []


def Test_ImportViolations_TestRelativeImportWithoutModule_ExpectNoViolations() -> None:
   node = ast.parse( 'from . import paths\n' ).body[ 0 ]

   assert PythonNamespaceImportStyle.import_violations( node, 'sample.py', { 'paths': 'Paths' } ) == []


def Test_CheckFile_TestReexportAndNamespaceImport_ExpectBothViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write(
      tmp_path,
      monkeypatch,
      'from api.paths import get_path\nimport os\n\nget_path = Paths.get_path\n' )

   assert PythonNamespaceImportStyle.check_file( path, { 'paths': 'Paths' } ) == [
      _namespace_import( 1, 'get_path' ),
      AppStringProvider.format(
         'lint.messages.reexport',
         path='sample.py',
         line=4,
         name='get_path',
         owner='Paths' ),
   ]


def Test_CheckFile_TestCleanSource_ExpectNoViolations(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'from api.paths import Paths\n\npath = Paths.get_path()\n' )

   assert PythonNamespaceImportStyle.check_file( path, { 'paths': 'Paths' } ) == []


def Test_CheckFile_TestSyntaxError_ExpectSyntaxErrorViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, monkeypatch, 'def broken( -> None:\n' )
   violations = PythonNamespaceImportStyle.check_file( path, {} )

   assert len( violations ) == 1
   assert violations[ 0 ].startswith( 'sample.py: ' )
