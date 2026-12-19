from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_tuple_annotation_style import PythonTupleAnnotationStyle

FILE_NAME = 'sample.py'


def _annotation( source: str ) -> ast.expr:
   return ast.parse( source, mode='eval' ).body


def _parents( node: ast.AST ) -> dict[ ast.AST, ast.AST ]:
   parents: dict[ ast.AST, ast.AST ] = {}

   for parent in ast.walk( node ):
      for child in ast.iter_child_nodes( parent ):
         parents[ child ] = parent

   return parents


def _tuple_nodes( node: ast.expr ) -> list[ ast.expr ]:
   return [
      child
      for child in ast.walk( node )
      if isinstance( child, ast.expr ) and PythonTupleAnnotationStyle.is_tuple_annotation( child )
   ]


def _report( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   annotation = _annotation( source )
   parents = _parents( annotation )
   violations: list[ HouseStyleViolation ] = []

   for node in _tuple_nodes( annotation ):
      PythonTupleAnnotationStyle.report_tuple_type( violations, tmp_path / FILE_NAME, node, parents )

   return violations


def _messages( violations: list[ HouseStyleViolation ] ) -> list[ str ]:
   return [ violation.message for violation in violations ]


def Test_IsEllipsisNode_TestEllipsis_ExpectTrue() -> None:
   assert PythonTupleAnnotationStyle.is_ellipsis_node( _annotation( '...' ) )


def Test_IsEllipsisNode_TestNone_ExpectFalse() -> None:
   assert not PythonTupleAnnotationStyle.is_ellipsis_node( _annotation( 'None' ) )


def Test_IsVariadicTupleAnnotation_TestVariadicTuple_ExpectTrue() -> None:
   assert PythonTupleAnnotationStyle.is_variadic_tuple_annotation( _annotation( 'tuple[ int, ... ]' ) )


def Test_IsVariadicTupleAnnotation_TestSingleEllipsis_ExpectFalse() -> None:
   assert not PythonTupleAnnotationStyle.is_variadic_tuple_annotation( _annotation( 'tuple[ ... ]' ) )


def Test_IsVariadicTupleAnnotation_TestTupleRecord_ExpectFalse() -> None:
   assert not PythonTupleAnnotationStyle.is_variadic_tuple_annotation( _annotation( 'tuple[ int, str ]' ) )


def Test_IsTupleAnnotation_TestTupleRecord_ExpectTrue() -> None:
   assert PythonTupleAnnotationStyle.is_tuple_annotation( _annotation( 'tuple[ int, str ]' ) )


def Test_IsTupleAnnotation_TestCapitalTupleRecord_ExpectTrue() -> None:
   assert PythonTupleAnnotationStyle.is_tuple_annotation( _annotation( 'Tuple[ int, str ]' ) )


def Test_IsTupleAnnotation_TestListType_ExpectFalse() -> None:
   assert not PythonTupleAnnotationStyle.is_tuple_annotation( _annotation( 'list[ int ]' ) )


def Test_IsTupleAnnotation_TestBareTuple_ExpectFalse() -> None:
   assert not PythonTupleAnnotationStyle.is_tuple_annotation( _annotation( 'tuple' ) )


def Test_IsDictKeyTuple_TestDictKeyTuple_ExpectTrue() -> None:
   annotation = _annotation( 'dict[ tuple[ int, int ], str ]' )
   tuple_node = _tuple_nodes( annotation )[ 0 ]

   assert PythonTupleAnnotationStyle.is_dict_key_tuple( tuple_node, _parents( annotation ) )


def Test_IsDictKeyTuple_TestMappingKeyTuple_ExpectTrue() -> None:
   annotation = _annotation( 'Mapping[ tuple[ int, int ], str ]' )
   tuple_node = _tuple_nodes( annotation )[ 0 ]

   assert PythonTupleAnnotationStyle.is_dict_key_tuple( tuple_node, _parents( annotation ) )


def Test_IsDictKeyTuple_TestDictValueTuple_ExpectFalse() -> None:
   annotation = _annotation( 'dict[ str, tuple[ int, int ] ]' )
   tuple_node = _tuple_nodes( annotation )[ 0 ]

   assert not PythonTupleAnnotationStyle.is_dict_key_tuple( tuple_node, _parents( annotation ) )


def Test_IsDateType_TestDateName_ExpectTrue() -> None:
   assert PythonTupleAnnotationStyle.is_date_type( _annotation( 'date' ) )


def Test_IsDateType_TestDateAttribute_ExpectTrue() -> None:
   assert PythonTupleAnnotationStyle.is_date_type( _annotation( 'datetime.date' ) )


def Test_IsDateType_TestOptionalDate_ExpectTrue() -> None:
   assert PythonTupleAnnotationStyle.is_date_type( _annotation( 'date | None' ) )


def Test_IsDateType_TestOptionalInt_ExpectFalse() -> None:
   assert not PythonTupleAnnotationStyle.is_date_type( _annotation( 'int | None' ) )


def Test_DateTupleNodes_TestMissingAnnotation_ExpectEmptyList() -> None:
   assert PythonTupleAnnotationStyle.date_tuple_nodes( None ) == []


def Test_DateTupleNodes_TestDateTuple_ExpectDateTupleNode() -> None:
   annotation = _annotation( 'tuple[ date, date ]' )

   assert PythonTupleAnnotationStyle.date_tuple_nodes( annotation ) == [ annotation ]


def Test_DateTupleNodes_TestAttributeDateTuple_ExpectDateTupleNode() -> None:
   annotation = _annotation( 'tuple[ datetime.date, datetime.date ]' )

   assert PythonTupleAnnotationStyle.date_tuple_nodes( annotation ) == [ annotation ]


def Test_DateTupleNodes_TestOptionalDateTuple_ExpectDateTupleNode() -> None:
   annotation = _annotation( 'tuple[ date | None, date ]' )

   assert PythonTupleAnnotationStyle.date_tuple_nodes( annotation ) == [ annotation ]


def Test_DateTupleNodes_TestVariadicTuple_ExpectEmptyList() -> None:
   assert PythonTupleAnnotationStyle.date_tuple_nodes( _annotation( 'tuple[ date, ... ]' ) ) == []


def Test_DateTupleNodes_TestTupleRecord_ExpectEmptyList() -> None:
   assert PythonTupleAnnotationStyle.date_tuple_nodes( _annotation( 'tuple[ int, str ]' ) ) == []


def Test_ReportTupleType_TestTupleRecord_ExpectTupleRecordViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'tuple[ int, str ]' ) ) == [
      AppStringProvider.format( 'lint.messages.tupleRecord' ),
   ]


def Test_ReportTupleType_TestVariadicTuple_ExpectVariadicTupleViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'tuple[ int, ... ]' ) ) == [
      AppStringProvider.format( 'lint.messages.variadicTuple' ),
   ]


def Test_ReportTupleType_TestDateTuple_ExpectDateTupleViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'tuple[ date, date ]' ) ) == [
      AppStringProvider.format( 'lint.messages.dateTuple' ),
   ]


def Test_ReportTupleType_TestSingleDateTuple_ExpectDateTupleViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'tuple[ date ]' ) ) == [
      AppStringProvider.format( 'lint.messages.dateTuple' ),
   ]


def Test_ReportTupleType_TestDictKeyTuple_ExpectDictKeyViolation( tmp_path: Path ) -> None:
   assert _messages( _report( tmp_path, 'dict[ tuple[ int, int ], str ]' ) ) == [
      AppStringProvider.format( 'lint.messages.tupleDictKey' ),
   ]


def Test_ReportTupleType_TestNestedTuple_ExpectOuterBeforeInner( tmp_path: Path ) -> None:
   violations = _report( tmp_path, 'tuple[ tuple[ date, date ], int ]' )

   assert [ ( violation.column, violation.message ) for violation in violations ] == [
      ( 1, AppStringProvider.format( 'lint.messages.tupleRecord' ) ),
      ( 8, AppStringProvider.format( 'lint.messages.dateTuple' ) ),
   ]
