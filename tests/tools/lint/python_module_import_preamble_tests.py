from __future__ import annotations

import ast

from tools.lint.python_module_import_preamble import PythonModuleImportPreamble


def _module( source: str ) -> ast.Module:
   return ast.parse( source )


def Test_GetModuleDocstringNode_TestDocstring_ExpectDocstringNode() -> None:
   result = PythonModuleImportPreamble.get_module_docstring_node( _module( '"""Doc."""\nimport os\n' ) )

   assert result is not None
   assert result.lineno == 1


def Test_GetModuleDocstringNode_TestImportFirst_ExpectNone() -> None:
   result = PythonModuleImportPreamble.get_module_docstring_node( _module( 'import os\n' ) )

   assert result is None


def Test_GetModuleDocstringNode_TestNumberFirst_ExpectNone() -> None:
   result = PythonModuleImportPreamble.get_module_docstring_node( _module( '1\nimport os\n' ) )

   assert result is None


def Test_GetModuleDocstringNode_TestEmptyModule_ExpectNone() -> None:
   result = PythonModuleImportPreamble.get_module_docstring_node( _module( '' ) )

   assert result is None


def Test_GetAllowedImportNodes_TestDocstringBeforeImports_ExpectPreambleImports() -> None:
   result = PythonModuleImportPreamble.get_allowed_import_nodes(
      _module( '"""Doc."""\nimport os\nfrom sys import argv\n\nx = 1\n' ) )

   assert len( result ) == 2


def Test_GetAllowedImportNodes_TestInlineImport_ExpectOnlyTopImports() -> None:
   result = PythonModuleImportPreamble.get_allowed_import_nodes(
      _module( 'import os\n\n\ndef f() -> None:\n   import sys\n' ) )

   assert len( result ) == 1


def Test_GetAllowedImportNodes_TestNoImports_ExpectEmptyList() -> None:
   result = PythonModuleImportPreamble.get_allowed_import_nodes( _module( 'x = 1\n' ) )

   assert result == []


def Test_GetImportInsertLine_TestFutureAndDocstring_ExpectDocstringEnd() -> None:
   result = PythonModuleImportPreamble.get_import_insert_line(
      _module( 'from __future__ import annotations\n"""Doc."""\n\nimport os\n' ) )

   assert result == 2


def Test_GetImportInsertLine_TestFutureOnly_ExpectFutureEnd() -> None:
   result = PythonModuleImportPreamble.get_import_insert_line(
      _module( 'from __future__ import annotations\n\nimport os\n' ) )

   assert result == 1


def Test_GetImportInsertLine_TestCodeFirst_ExpectStart() -> None:
   result = PythonModuleImportPreamble.get_import_insert_line( _module( 'x = 1\nimport os\n' ) )

   assert result == 0
