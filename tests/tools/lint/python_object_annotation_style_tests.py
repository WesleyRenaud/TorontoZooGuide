from __future__ import annotations

import ast

from tools.lint.python_object_annotation_style import PythonObjectAnnotationStyle


def _annotation( source: str ) -> ast.expr:
   return ast.parse( source, mode='eval' ).body


def Test_IsStrObjectMappingAnnotation_TestDictStrObject_ExpectTrue() -> None:
   assert PythonObjectAnnotationStyle.is_str_object_mapping_annotation(
      _annotation( 'dict[ str, object ]' ) )


def Test_IsStrObjectMappingAnnotation_TestMappingStrObject_ExpectTrue() -> None:
   assert PythonObjectAnnotationStyle.is_str_object_mapping_annotation(
      _annotation( 'Mapping[ str, object ]' ) )


def Test_IsStrObjectMappingAnnotation_TestDictIntObject_ExpectFalse() -> None:
   assert not PythonObjectAnnotationStyle.is_str_object_mapping_annotation( _annotation( 'dict[ int, object ]' ) )


def Test_IsStrObjectMappingAnnotation_TestBareObject_ExpectFalse() -> None:
   assert not PythonObjectAnnotationStyle.is_str_object_mapping_annotation( _annotation( 'object' ) )


def Test_AllowedObjectNameNodes_TestMissingAnnotation_ExpectEmptySet() -> None:
   assert PythonObjectAnnotationStyle.allowed_object_name_nodes( None ) == set()


def Test_AllowedObjectNameNodes_TestDictStrObject_ExpectValueNode() -> None:
   annotation = _annotation( 'dict[ str, object ]' )
   assert isinstance( annotation, ast.Subscript )
   assert isinstance( annotation.slice, ast.Tuple )

   assert PythonObjectAnnotationStyle.allowed_object_name_nodes( annotation ) == { annotation.slice.elts[ 1 ] }


def Test_AnnotationUsesDisallowedObject_TestMissingAnnotation_ExpectFalse() -> None:
   assert not PythonObjectAnnotationStyle.annotation_uses_disallowed_object( None )


def Test_AnnotationUsesDisallowedObject_TestBareObject_ExpectTrue() -> None:
   assert PythonObjectAnnotationStyle.annotation_uses_disallowed_object( _annotation( 'object' ) )


def Test_AnnotationUsesDisallowedObject_TestListObject_ExpectTrue() -> None:
   assert PythonObjectAnnotationStyle.annotation_uses_disallowed_object( _annotation( 'list[ object ]' ) )


def Test_AnnotationUsesDisallowedObject_TestDictStrObject_ExpectFalse() -> None:
   assert not PythonObjectAnnotationStyle.annotation_uses_disallowed_object(
      _annotation( 'dict[ str, object ]' ) )


def Test_AnnotationUsesDisallowedObject_TestMappingStrObject_ExpectFalse() -> None:
   assert not PythonObjectAnnotationStyle.annotation_uses_disallowed_object(
      _annotation( 'Mapping[ str, object ]' ) )


def Test_AnnotationUsesDisallowedObject_TestDictStrInt_ExpectFalse() -> None:
   assert not PythonObjectAnnotationStyle.annotation_uses_disallowed_object( _annotation( 'dict[ str, int ]' ) )


def Test_AnnotationUsesDisallowedObject_TestNestedObjectInsideAllowedMapping_ExpectTrue() -> None:
   assert PythonObjectAnnotationStyle.annotation_uses_disallowed_object(
      _annotation( 'dict[ str, list[ object ] ]' ) )
