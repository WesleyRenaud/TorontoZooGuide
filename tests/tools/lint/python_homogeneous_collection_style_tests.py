from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_homogeneous_collection_style import PythonHomogeneousCollectionStyle

FILE_NAME = 'sample.py'


def _annotation( source: str ) -> ast.expr:
   return ast.parse( source, mode='eval' ).body


def _import( source: str ) -> ast.Import | ast.ImportFrom:
   node = ast.parse( source ).body[ 0 ]
   assert isinstance( node, ( ast.Import, ast.ImportFrom ) )
   return node


def _messages( violations: list[ HouseStyleViolation ] ) -> list[ str ]:
   return [ violation.message for violation in violations ]


def _collection_message( name: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.homogeneousCollection',
      name=name )


def Test_DisallowedHomogeneousCollectionMessage_TestBareSequence_ExpectSequenceMessage() -> None:
   result = PythonHomogeneousCollectionStyle.disallowed_homogeneous_collection_message( _annotation( 'Sequence' ) )

   assert result == _collection_message( 'Sequence' )


def Test_DisallowedHomogeneousCollectionMessage_TestIterableOfInt_ExpectIterableMessage() -> None:
   result = PythonHomogeneousCollectionStyle.disallowed_homogeneous_collection_message( _annotation( 'Iterable[ int ]' ) )

   assert result == _collection_message( 'Iterable' )


def Test_DisallowedHomogeneousCollectionMessage_TestAttributeSequence_ExpectSequenceMessage() -> None:
   result = PythonHomogeneousCollectionStyle.disallowed_homogeneous_collection_message( _annotation( 'typing.Sequence[ int ]' ) )

   assert result == _collection_message( 'Sequence' )


def Test_DisallowedHomogeneousCollectionMessage_TestListOfInt_ExpectNone() -> None:
   assert PythonHomogeneousCollectionStyle.disallowed_homogeneous_collection_message( _annotation( 'list[ int ]' ) ) == None


def Test_IterDisallowedHomogeneousCollectionNodes_TestMissingAnnotation_ExpectEmptyList() -> None:
   assert PythonHomogeneousCollectionStyle.iter_disallowed_homogeneous_collection_nodes( None ) == []


def Test_IterDisallowedHomogeneousCollectionNodes_TestIterableOfInt_ExpectSubscriptOnly() -> None:
   annotation = _annotation( 'Iterable[ int ]' )

   assert PythonHomogeneousCollectionStyle.iter_disallowed_homogeneous_collection_nodes( annotation ) == [ annotation ]


def Test_IterDisallowedHomogeneousCollectionNodes_TestNestedSequence_ExpectNestedNode() -> None:
   annotation = _annotation( 'dict[ str, list[ Sequence[ int ] ] ]' )
   nodes = PythonHomogeneousCollectionStyle.iter_disallowed_homogeneous_collection_nodes( annotation )

   assert [ ast.unparse( node ) for node in nodes ] == [ 'Sequence[int]' ]


def Test_ReportDisallowedHomogeneousCollections_TestBareSequence_ExpectCollectionViolation( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   PythonHomogeneousCollectionStyle.report_disallowed_homogeneous_collections(
      violations,
      tmp_path / FILE_NAME,
      _annotation( 'Sequence' ) )

   assert _messages( violations ) == [ _collection_message( 'Sequence' ) ]


def Test_ReportDisallowedHomogeneousCollections_TestListOfInt_ExpectNoViolations( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   PythonHomogeneousCollectionStyle.report_disallowed_homogeneous_collections(
      violations,
      tmp_path / FILE_NAME,
      _annotation( 'list[ int ]' ) )

   assert violations == []


def Test_ReportDisallowedCollectionImport_TestCollectionImport_ExpectImportViolations( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   PythonHomogeneousCollectionStyle.report_disallowed_collection_import(
      violations,
      tmp_path / FILE_NAME,
      _import( 'from typing import Iterable, Sequence, List' ) )

   assert _messages( violations ) == [
      AppStringProvider.format(
         'lint.messages.doNotImportCollection',
         name='Iterable' ),
      AppStringProvider.format(
         'lint.messages.doNotImportCollection',
         name='Sequence' ),
   ]


def Test_ReportDisallowedCollectionImport_TestDottedImport_ExpectImportViolation( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   PythonHomogeneousCollectionStyle.report_disallowed_collection_import(
      violations,
      tmp_path / FILE_NAME,
      _import( 'import collections.abc.Iterable' ) )

   assert _messages( violations ) == [
      AppStringProvider.format(
         'lint.messages.doNotImportCollection',
         name='Iterable' ),
   ]


def Test_ReportDisallowedCollectionImport_TestPlainImport_ExpectNoViolations( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   PythonHomogeneousCollectionStyle.report_disallowed_collection_import(
      violations,
      tmp_path / FILE_NAME,
      _import( 'import os' ) )

   assert violations == []
