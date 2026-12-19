from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_inline_import_style import PythonInlineImportStyle

FILE_NAME = 'sample.py'
DOCSTRING_SOURCE = '"""Doc."""\nimport os\n'
NO_DOCSTRING_SOURCE = 'import os\n'
NUMBER_FIRST_SOURCE = '1\nimport os\n'
EMPTY_SOURCE = ''
PREAMBLE_SOURCE = '"""Doc."""\nimport os\nfrom sys import argv\n\nx = 1\n'
INLINE_SOURCE = 'import os\n\n\ndef f() -> None:\n   import sys\n'
CLEAN_SOURCE = 'import os\nimport sys\n'
FUTURE_AND_DOCSTRING_SOURCE = 'from __future__ import annotations\n"""Doc."""\n\nimport os\n'
FUTURE_ONLY_SOURCE = 'from __future__ import annotations\n\nimport os\n'
CODE_FIRST_SOURCE = 'x = 1\nimport os\n'
HOIST_SOURCE = 'import os\n\n\ndef f() -> None:\n   import sys\n   return sys\n'
HOISTED_SOURCE = 'import os\nimport sys\n\n\ndef f() -> None:\n   return sys\n'
HOIST_DUPLICATE_SOURCE = 'import os\n\n\ndef f() -> None:\n   import os\n   return os\n'
HOISTED_DUPLICATE_SOURCE = 'import os\n\n\ndef f() -> None:\n   return os\n'
HOIST_NO_TRAILING_NEWLINE_SOURCE = 'import sys\n\n\ndef f() -> None:\n   import os\n   return os'
HOISTED_NO_TRAILING_NEWLINE_SOURCE = 'import os\nimport sys\n\n\ndef f() -> None:\n   return os'
SYNTAX_ERROR_SOURCE = 'def broken( -> None:\n'
INLINE_LINE = 5
PREAMBLE_COUNT = 2
FUTURE_END_LINE = 1
DOCSTRING_END_LINE = 2


def _write( tmp_path: Path, source: str ) -> Path:
   path = tmp_path / FILE_NAME
   path.write_text( source )
   return path


def _module( source: str ) -> ast.Module:
   return ast.parse( source )


def Test_GetModuleDocstringNode_TestDocstring_ExpectDocstringNode() -> None:
   result = PythonInlineImportStyle.get_module_docstring_node( _module( DOCSTRING_SOURCE ) )

   assert result is not None
   assert result.lineno == FUTURE_END_LINE


def Test_GetModuleDocstringNode_TestImportFirst_ExpectNone() -> None:
   result = PythonInlineImportStyle.get_module_docstring_node( _module( NO_DOCSTRING_SOURCE ) )

   assert result is None


def Test_GetModuleDocstringNode_TestNumberFirst_ExpectNone() -> None:
   result = PythonInlineImportStyle.get_module_docstring_node( _module( NUMBER_FIRST_SOURCE ) )

   assert result is None


def Test_GetModuleDocstringNode_TestEmptyModule_ExpectNone() -> None:
   result = PythonInlineImportStyle.get_module_docstring_node( _module( EMPTY_SOURCE ) )

   assert result is None


def Test_GetAllowedImportNodes_TestDocstringBeforeImports_ExpectPreambleImports() -> None:
   result = PythonInlineImportStyle.get_allowed_import_nodes( _module( PREAMBLE_SOURCE ) )

   assert len( result ) == PREAMBLE_COUNT


def Test_GetAllowedImportNodes_TestInlineImport_ExpectOnlyTopImports() -> None:
   result = PythonInlineImportStyle.get_allowed_import_nodes( _module( INLINE_SOURCE ) )

   assert len( result ) == 1


def Test_GetImportPreambleNodes_TestPreamble_ExpectAllowedImports() -> None:
   tree = _module( PREAMBLE_SOURCE )

   result = PythonInlineImportStyle.get_import_preamble_nodes( tree )

   assert result == PythonInlineImportStyle.get_allowed_import_nodes( tree )


def Test_FindInlineImportViolations_TestInlineImport_ExpectViolation( tmp_path: Path ) -> None:
   path = _write( tmp_path, INLINE_SOURCE )

   result = PythonInlineImportStyle.find_inline_import_violations(
      path,
      _module( INLINE_SOURCE ) )

   assert result == [
      AppStringProvider.format(
         'lint.messages.inlineImport',
         path=path.as_posix(),
         line=INLINE_LINE ),
   ]


def Test_FindInlineImportViolations_TestTopImports_ExpectNoViolations( tmp_path: Path ) -> None:
   path = _write( tmp_path, CLEAN_SOURCE )

   result = PythonInlineImportStyle.find_inline_import_violations(
      path,
      _module( CLEAN_SOURCE ) )

   assert result == []


def Test_GetImportInsertLine_TestFutureAndDocstring_ExpectDocstringEnd() -> None:
   result = PythonInlineImportStyle.get_import_insert_line(
      _module( FUTURE_AND_DOCSTRING_SOURCE ) )

   assert result == DOCSTRING_END_LINE


def Test_GetImportInsertLine_TestFutureOnly_ExpectFutureEnd() -> None:
   result = PythonInlineImportStyle.get_import_insert_line( _module( FUTURE_ONLY_SOURCE ) )

   assert result == FUTURE_END_LINE


def Test_GetImportInsertLine_TestCodeFirst_ExpectStart() -> None:
   result = PythonInlineImportStyle.get_import_insert_line( _module( CODE_FIRST_SOURCE ) )

   assert result == 0


def Test_HoistInlineImports_TestInlineImport_ExpectHoistedImport( tmp_path: Path ) -> None:
   path = _write( tmp_path, HOIST_SOURCE )

   result = PythonInlineImportStyle.hoist_inline_imports( path )

   assert result == True
   assert path.read_text() == HOISTED_SOURCE


def Test_HoistInlineImports_TestDuplicateInlineImport_ExpectDuplicateRemoved( tmp_path: Path ) -> None:
   path = _write( tmp_path, HOIST_DUPLICATE_SOURCE )

   result = PythonInlineImportStyle.hoist_inline_imports( path )

   assert result == True
   assert path.read_text() == HOISTED_DUPLICATE_SOURCE


def Test_HoistInlineImports_TestNoTrailingNewline_ExpectNoTrailingNewline( tmp_path: Path ) -> None:
   path = _write( tmp_path, HOIST_NO_TRAILING_NEWLINE_SOURCE )

   result = PythonInlineImportStyle.hoist_inline_imports( path )

   assert result == True
   assert path.read_text() == HOISTED_NO_TRAILING_NEWLINE_SOURCE


def Test_HoistInlineImports_TestTopImports_ExpectUnchanged( tmp_path: Path ) -> None:
   path = _write( tmp_path, CLEAN_SOURCE )

   result = PythonInlineImportStyle.hoist_inline_imports( path )

   assert result == False
   assert path.read_text() == CLEAN_SOURCE


def Test_HoistInlineImports_TestSyntaxError_ExpectFalse( tmp_path: Path ) -> None:
   path = _write( tmp_path, SYNTAX_ERROR_SOURCE )

   result = PythonInlineImportStyle.hoist_inline_imports( path )

   assert result == False
   assert path.read_text() == SYNTAX_ERROR_SOURCE
