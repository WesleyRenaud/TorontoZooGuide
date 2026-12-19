from __future__ import annotations

import ast

from tools.lint.python_annotation_type_name import PythonAnnotationTypeName


def _annotation( source: str ) -> ast.expr:
   node = ast.parse( source ).body[ 0 ]
   assert isinstance( node, ast.AnnAssign )
   return node.annotation


def Test_GetName_TestName_ExpectName() -> None:
   assert PythonAnnotationTypeName.get_name( _annotation( 'x: int' ) ) == 'int'


def Test_GetName_TestAttribute_ExpectAttributeName() -> None:
   assert PythonAnnotationTypeName.get_name( _annotation( 'x: datetime.date' ) ) == 'date'


def Test_GetName_TestSubscript_ExpectNone() -> None:
   assert PythonAnnotationTypeName.get_name( _annotation( 'x: list[ int ]' ) ) == None
