from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_inline_import_style import PythonInlineImportStyle


def _write( tmp_path: Path, source: str ) -> Path:
   path = tmp_path / 'sample.py'
   path.write_text( source )
   return path


def Test_FindInlineImportViolations_TestInlineImport_ExpectViolation( tmp_path: Path ) -> None:
   source = 'import os\n\n\ndef f() -> None:\n   import sys\n'
   path = _write( tmp_path, source )

   result = PythonInlineImportStyle.find_inline_import_violations(
      path,
      ast.parse( source ) )

   assert result == [
      AppStringProvider.format(
         'lint.messages.inlineImport',
         path=path.as_posix(),
         line=5 ),
   ]


def Test_FindInlineImportViolations_TestImportAfterCode_ExpectViolation( tmp_path: Path ) -> None:
   source = 'import os\n\nx = 1\nimport sys\n'
   path = _write( tmp_path, source )

   result = PythonInlineImportStyle.find_inline_import_violations(
      path,
      ast.parse( source ) )

   assert result == [
      AppStringProvider.format(
         'lint.messages.inlineImport',
         path=path.as_posix(),
         line=4 ),
   ]


def Test_FindInlineImportViolations_TestTopImports_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'import os\nimport sys\n'
   path = _write( tmp_path, source )

   result = PythonInlineImportStyle.find_inline_import_violations(
      path,
      ast.parse( source ) )

   assert result == []
