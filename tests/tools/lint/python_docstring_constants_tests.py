from __future__ import annotations

import ast

from tools.lint.python_docstring_constants import PythonDocstringConstants

SOURCE = '"""Module doc."""\n\nVALUE = \'value\'\n\n\ndef f() -> str:\n   \'function doc\'\n   return \'body\'\n\n\nclass A():\n   \'class doc\'\n\n\nasync def g() -> str:\n   \'async doc\'\n   return \'async body\'\n'
NO_DOCSTRINGS = 'VALUE = \'value\'\n\n\ndef f() -> str:\n   return \'body\'\n\n\ndef empty() -> None:\n   pass\n'


def _string_constant_ids( tree: ast.AST ) -> dict[ str, int ]:
   ids: dict[ str, int ] = {}

   for node in ast.walk( tree ):
      if isinstance( node, ast.Constant ) and isinstance( node.value, str ):
         ids[ node.value ] = id( node )

   return ids


def Test_DocstringConstantIds_TestDocstrings_ExpectDocstringConstants() -> None:
   tree = ast.parse( SOURCE )
   ids = _string_constant_ids( tree )

   assert PythonDocstringConstants.docstring_constant_ids( tree ) == {
      ids[ 'Module doc.' ],
      ids[ 'function doc' ],
      ids[ 'class doc' ],
      ids[ 'async doc' ],
   }


def Test_DocstringConstantIds_TestNoDocstrings_ExpectEmptySet() -> None:
   tree = ast.parse( NO_DOCSTRINGS )

   assert PythonDocstringConstants.docstring_constant_ids( tree ) == set()


def Test_DocstringConstantIds_TestExpressionTree_ExpectNoModuleDocstring() -> None:
   expression = ast.parse( '\'text\'', mode='eval' )

   assert PythonDocstringConstants.docstring_constant_ids( expression ) == set()
