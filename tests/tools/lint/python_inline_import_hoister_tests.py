from __future__ import annotations

from pathlib import Path

from tools.lint.python_inline_import_hoister import PythonInlineImportHoister


def _write( tmp_path: Path, source: str ) -> Path:
   path = tmp_path / 'sample.py'
   path.write_text( source )
   return path


def Test_HoistInlineImports_TestInlineImport_ExpectHoistedImport( tmp_path: Path ) -> None:
   path = _write( tmp_path, 'import os\n\n\ndef f() -> None:\n   import sys\n   return sys\n' )

   result = PythonInlineImportHoister.hoist_inline_imports( path )

   assert result == True
   assert path.read_text() == 'import os\nimport sys\n\n\ndef f() -> None:\n   return sys\n'


def Test_HoistInlineImports_TestDuplicateInlineImport_ExpectDuplicateRemoved( tmp_path: Path ) -> None:
   path = _write( tmp_path, 'import os\n\n\ndef f() -> None:\n   import os\n   return os\n' )

   result = PythonInlineImportHoister.hoist_inline_imports( path )

   assert result == True
   assert path.read_text() == 'import os\n\n\ndef f() -> None:\n   return os\n'


def Test_HoistInlineImports_TestNoTrailingNewline_ExpectNoTrailingNewline( tmp_path: Path ) -> None:
   path = _write( tmp_path, 'import sys\n\n\ndef f() -> None:\n   import os\n   return os' )

   result = PythonInlineImportHoister.hoist_inline_imports( path )

   assert result == True
   assert path.read_text() == 'import os\nimport sys\n\n\ndef f() -> None:\n   return os'


def Test_HoistInlineImports_TestFutureAndDocstring_ExpectImportAfterDocstring( tmp_path: Path ) -> None:
   path = _write(
      tmp_path,
      'from __future__ import annotations\n"""Doc."""\n\n\ndef f() -> None:\n   import os\n   return os\n' )

   result = PythonInlineImportHoister.hoist_inline_imports( path )

   assert result == True
   assert path.read_text() == (
      '"""Doc."""\nfrom __future__ import annotations\n\nimport os\n\n\ndef f() -> None:\n   return os\n' )


def Test_HoistInlineImports_TestMultilineInlineImport_ExpectHoistedImport( tmp_path: Path ) -> None:
   path = _write(
      tmp_path,
      'import os\n\n\ndef f() -> None:\n   from sys import (\n      argv,\n   )\n   return argv\n' )

   result = PythonInlineImportHoister.hoist_inline_imports( path )

   assert result == True
   assert path.read_text() == (
      'import os\nfrom sys import argv\n\n\ndef f() -> None:\n   return argv\n' )


def Test_HoistInlineImports_TestTopImports_ExpectUnchanged( tmp_path: Path ) -> None:
   path = _write( tmp_path, 'import os\nimport sys\n' )

   result = PythonInlineImportHoister.hoist_inline_imports( path )

   assert result == False
   assert path.read_text() == 'import os\nimport sys\n'


def Test_HoistInlineImports_TestSyntaxError_ExpectFalse( tmp_path: Path ) -> None:
   path = _write( tmp_path, 'def broken( -> None:\n' )

   result = PythonInlineImportHoister.hoist_inline_imports( path )

   assert result == False
   assert path.read_text() == 'def broken( -> None:\n'


def Test_BuildUpdatedLines_TestBlankLinesAtInsertPoint_ExpectExtraBlankRemoved() -> None:
   result = PythonInlineImportHoister._build_updated_lines(
      [ '', '', '', 'x = 1' ],
      set(),
      2,
      [] )

   assert result == [ '', '', 'x = 1' ]
