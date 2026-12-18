from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_type_annotation_style import PythonTypeAnnotationStyle

FILE_NAME = 'sample.py'
FULLY_TYPED = 'def f( a: int, *args: int, **kwargs: str ) -> list[ int ]:\n   return args\n\n\nclass A():\n   def __init__( self, a: int ) -> None:\n      self.a: int = a\n'
UNTYPED_FUNCTION = 'def f( a ):\n   return a\n'
UNTYPED_VARIADIC = 'def f( *args, **kwargs ) -> None:\n   pass\n'
UNTYPED_INIT = 'class A():\n   def __init__( self ) -> None:\n      pass\n'
INIT_WITHOUT_RETURN = 'class A():\n   def __init__( self ):\n      pass\n'
OBJECT_TYPES = 'def f( a: object ) -> object:\n   return a\n'
JSON_PAYLOAD = 'def f( a: dict[ str, object ] ) -> Mapping[ str, object ]:\n   return a\n'
COLLECTION_IMPORT = 'from typing import Iterable\n'
COLLECTION_TYPES = 'def f( a: Sequence[ int ] ) -> Iterable:\n   return a\n'
TUPLE_TYPES = 'def f( a: tuple[ int, str ] ) -> None:\n   pass\n'
VARIADIC_TUPLE = 'def f( a: tuple[ int, ... ] ) -> None:\n   pass\n'
DATE_TUPLE = 'def f( a: tuple[ date, date ] ) -> None:\n   pass\n'
DICT_KEY_TUPLE = 'def f( a: dict[ tuple[ int, int ], str ] ) -> None:\n   pass\n'


def _check( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   path = tmp_path / FILE_NAME
   path.write_text( source )
   return PythonTypeAnnotationStyle.check_file( path, ast.parse( source ) )


def _messages( violations: list[ HouseStyleViolation ] ) -> list[ str ]:
   return [ violation.message for violation in violations ]


def Test_CheckFile_TestFullyTyped_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, FULLY_TYPED ) == []


def Test_CheckFile_TestUntypedFunction_ExpectMissingTypes( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, UNTYPED_FUNCTION ) ) == [
      AppStringProvider.format(
         'lint.messages.missingArgumentType',
         name='a' ),
      AppStringProvider.format(
         'lint.messages.missingReturnType',
         name='f' ),
   ]


def Test_CheckFile_TestUntypedVariadicArguments_ExpectMissingTypes( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, UNTYPED_VARIADIC ) ) == [
      AppStringProvider.format(
         'lint.messages.missingVarargType',
         name='args' ),
      AppStringProvider.format(
         'lint.messages.missingKwargType',
         name='kwargs' ),
   ]


def Test_CheckFile_TestUntypedInit_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, UNTYPED_INIT ) == []


def Test_CheckFile_TestInitWithoutReturn_ExpectMissingInitReturn( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, INIT_WITHOUT_RETURN ) ) == [
      AppStringProvider.format( 'lint.messages.missingInitReturn' ),
   ]


def Test_CheckFile_TestObjectTypes_ExpectObjectViolations( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, OBJECT_TYPES ) ) == [
      AppStringProvider.format(
         'lint.messages.objectArgumentType',
         name='a' ),
      AppStringProvider.format(
         'lint.messages.objectReturnType',
         name='f' ),
   ]


def Test_CheckFile_TestJsonPayloadMappings_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, JSON_PAYLOAD ) == []


def Test_CheckFile_TestCollectionImport_ExpectImportViolation( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, COLLECTION_IMPORT ) ) == [
      AppStringProvider.format(
         'lint.messages.doNotImportCollection',
         name='Iterable' ),
   ]


def Test_CheckFile_TestCollectionTypes_ExpectCollectionViolations( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, COLLECTION_TYPES ) ) == [
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Sequence' ),
      AppStringProvider.format(
         'lint.messages.homogeneousCollection',
         name='Iterable' ),
   ]


def Test_CheckFile_TestTupleRecord_ExpectTupleRecordViolation( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, TUPLE_TYPES ) ) == [
      AppStringProvider.format( 'lint.messages.tupleRecord' ),
   ]


def Test_CheckFile_TestVariadicTuple_ExpectVariadicTupleViolation( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, VARIADIC_TUPLE ) ) == [
      AppStringProvider.format( 'lint.messages.variadicTuple' ),
   ]


def Test_CheckFile_TestDateTuple_ExpectDateTupleViolation( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, DATE_TUPLE ) ) == [
      AppStringProvider.format( 'lint.messages.dateTuple' ),
   ]


def Test_CheckFile_TestDictKeyTuple_ExpectDictKeyViolation( tmp_path: Path ) -> None:
   assert _messages( _check( tmp_path, DICT_KEY_TUPLE ) ) == [
      AppStringProvider.format( 'lint.messages.tupleDictKey' ),
   ]
