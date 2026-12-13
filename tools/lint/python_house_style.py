from __future__ import annotations

import ast
from fnmatch import fnmatch
from io import BytesIO
from pathlib import Path
import tokenize
import tomllib
from typing import Any

from api.app_string_provider import AppStringProvider
from tools.lint.project_root import ProjectRoot


class PythonHouseStyle():
   ROOT = ProjectRoot.find()
   SKIP_TOKEN_TYPES = {
      tokenize.NL,
      tokenize.NEWLINE,
      tokenize.INDENT,
      tokenize.DEDENT,
      tokenize.COMMENT,
      tokenize.ENCODING
   }
   OPENERS = {
      '(': ')',
      '[': ']',
      '{': '}'
   }
   CLOSERS = {
      ')': '(',
      ']': '[',
      '}': '{'
   }
   DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES = frozenset( { 'Iterable', 'Sequence' } )


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      try:
         return path.relative_to( cls.ROOT ).as_posix()

      except ValueError:
         return path.as_posix()


   @classmethod
   def load_style_config( cls ) -> dict[ str, Any ]:
      pyproject_path = cls.ROOT / 'pyproject.toml'

      if not pyproject_path.exists():
         return {}

      return (
         tomllib.loads( pyproject_path.read_text() )
         .get( 'tool', {} )
         .get( 'tzg_python_style', {} )
      )


   @classmethod
   def get_definition_start_line( cls, node: ast.AST ) -> int:
      if getattr( node, 'decorator_list', None ):
         return min( decorator.lineno for decorator in node.decorator_list )

      return node.lineno


   @classmethod
   def is_str_object_mapping_annotation( cls, node: ast.expr ) -> bool:
      if not isinstance( node, ast.Subscript ):
         return False

      if not isinstance( node.value, ast.Name ) or node.value.id not in { 'dict', 'Mapping' }:
         return False

      if not isinstance( node.slice, ast.Tuple ) or len( node.slice.elts ) != 2:
         return False

      key_type, value_type = node.slice.elts

      return (
         isinstance( key_type, ast.Name )
         and key_type.id == 'str'
         and isinstance( value_type, ast.Name )
         and value_type.id == 'object' )


   @classmethod
   def allowed_object_name_nodes( cls, annotation: ast.expr | None ) -> set[ ast.AST ]:
      if annotation is None:
         return set()

      allowed_object_nodes: set[ ast.AST ] = set()

      for node in ast.walk( annotation ):
         if cls.is_str_object_mapping_annotation( node ):
            allowed_object_nodes.add( node.slice.elts[ 1 ] )

      return allowed_object_nodes


   @classmethod
   def annotation_uses_disallowed_object( cls, annotation: ast.expr | None ) -> bool:
      if annotation is None:
         return False

      allowed_object_nodes = cls.allowed_object_name_nodes( annotation )

      for child in ast.walk( annotation ):
         if isinstance( child, ast.Name ) and child.id == 'object' and child not in allowed_object_nodes:
            return True

      return False


   @classmethod
   def annotation_type_name( cls, node: ast.expr ) -> str | None:
      if isinstance( node, ast.Name ):
         return node.id

      if isinstance( node, ast.Attribute ):
         return node.attr

      return None


   @classmethod
   def is_ellipsis_node( cls, node: ast.expr ) -> bool:
      return isinstance( node, ast.Constant ) and node.value is Ellipsis


   @classmethod
   def is_variadic_tuple_annotation( cls, node: ast.expr ) -> bool:
      if not isinstance( node, ast.Subscript ):
         return False

      if cls.annotation_type_name( node.value ) not in { 'tuple', 'Tuple' }:
         return False

      slice_node = node.slice

      if not isinstance( slice_node, ast.Tuple ) or len( slice_node.elts ) < 2:
         return False

      return cls.is_ellipsis_node( slice_node.elts[ -1 ] )


   @classmethod
   def annotation_contains_tuple( cls, node: ast.expr ) -> bool:
      for child in ast.walk( node ):
         if isinstance( child, ast.Subscript ) and cls.annotation_type_name( child.value ) in { 'tuple', 'Tuple' }:
            return True

      return False


   @classmethod
   def tuple_dict_key_nodes( cls, annotation: ast.expr | None ) -> list[ ast.expr ]:
      if annotation is None:
         return []

      found: list[ ast.expr ] = []

      for child in ast.walk( annotation ):
         if not isinstance( child, ast.Subscript ):
            continue

         if cls.annotation_type_name( child.value ) not in { 'dict', 'Dict', 'Mapping' }:
            continue

         if not isinstance( child.slice, ast.Tuple ) or child.slice.elts == []:
            continue

         if cls.annotation_contains_tuple( child.slice.elts[ 0 ] ):
            found.append( child )

      return found


   @classmethod
   def report_tuple_dict_keys(
         cls,
         violations: list[ tuple[ str, int, int, str ] ],
         path: Path,
         annotation: ast.expr | None ) -> None:
      for node in cls.tuple_dict_key_nodes( annotation ):
         cls.add_violation(
            violations,
            path,
            node.lineno or 1,
            ( node.col_offset or 0 ) + 1,
            AppStringProvider.format( 'lint.messages.tupleDictKey' ) )


   @classmethod
   def is_date_type( cls, node: ast.expr ) -> bool:
      if isinstance( node, ast.Name ) and node.id == 'date':
         return True

      if isinstance( node, ast.Attribute ) and node.attr == 'date':
         return True

      if isinstance( node, ast.BinOp ) and isinstance( node.op, ast.BitOr ):
         sides = ( node.left, node.right )
         return (
            any( cls.is_date_type( side ) for side in sides )
            and any( isinstance( side, ast.Constant ) and side.value is None for side in sides )
         )

      return False


   @classmethod
   def date_tuple_nodes( cls, annotation: ast.expr | None ) -> list[ ast.expr ]:
      if annotation is None:
         return []

      found: list[ ast.expr ] = []

      for child in ast.walk( annotation ):
         if not isinstance( child, ast.Subscript ):
            continue

         if cls.annotation_type_name( child.value ) not in { 'tuple', 'Tuple' }:
            continue

         elements = child.slice.elts if isinstance( child.slice, ast.Tuple ) else [ child.slice ]

         if elements == [] or any( cls.is_ellipsis_node( element ) for element in elements ):
            continue

         if all( cls.is_date_type( element ) for element in elements ):
            found.append( child )

      return found


   @classmethod
   def report_date_tuples(
         cls,
         violations: list[ tuple[ str, int, int, str ] ],
         path: Path,
         annotation: ast.expr | None ) -> None:
      for node in cls.date_tuple_nodes( annotation ):
         cls.add_violation(
            violations,
            path,
            node.lineno or 1,
            ( node.col_offset or 0 ) + 1,
            AppStringProvider.format( 'lint.messages.dateTuple' ) )


   @classmethod
   def disallowed_homogeneous_collection_message( cls, node: ast.expr ) -> str | None:
      if isinstance( node, ast.Subscript ):
         subscript_name = cls.annotation_type_name( node.value )

         if subscript_name in cls.DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES:
            return AppStringProvider.format(
               'lint.messages.homogeneousCollection',
               name=subscript_name )

         if cls.is_variadic_tuple_annotation( node ):
            return AppStringProvider.format( 'lint.messages.variadicTuple' )

         return None

      type_name = cls.annotation_type_name( node )

      if type_name in cls.DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES:
         return AppStringProvider.format(
            'lint.messages.homogeneousCollection',
            name=type_name )

      return None


   @classmethod
   def iter_disallowed_homogeneous_collection_nodes(
         cls,
         annotation: ast.expr | None ) -> list[ ast.expr ]:
      if annotation is None:
         return []

      subscript_values = {
         child.value
         for child in ast.walk( annotation )
         if isinstance( child, ast.Subscript )
      }
      disallowed_nodes: list[ ast.expr ] = []

      for child in ast.walk( annotation ):
         if not isinstance( child, ast.expr ):
            continue

         if child in subscript_values:
            continue

         if cls.disallowed_homogeneous_collection_message( child ) is not None:
            disallowed_nodes.append( child )

      return disallowed_nodes


   @classmethod
   def report_disallowed_homogeneous_collections(
         cls,
         violations: list[ tuple[ str, int, int, str ] ],
         path: Path,
         annotation: ast.expr | None ) -> None:
      for node in cls.iter_disallowed_homogeneous_collection_nodes( annotation ):
         message = cls.disallowed_homogeneous_collection_message( node )

         if message is None:
            continue

         cls.add_violation(
            violations,
            path,
            node.lineno or 1,
            ( node.col_offset or 0 ) + 1,
            message )


   @classmethod
   def check_disallowed_collection_imports(
         cls,
         path: Path,
         tree: ast.AST ) -> list[ tuple[ str, int, int, str ] ]:
      violations: list[ tuple[ str, int, int, str ] ] = []

      for node in ast.walk( tree ):
         if not isinstance( node, ( ast.Import, ast.ImportFrom ) ):
            continue

         for alias in node.names:
            imported_name = alias.name.rsplit( '.', 1 )[ -1 ]

            if imported_name not in cls.DISALLOWED_HOMOGENEOUS_COLLECTION_NAMES:
               continue

            cls.add_violation(
               violations,
               path,
               node.lineno,
               ( node.col_offset or 0 ) + 1,
               AppStringProvider.format(
                  'lint.messages.doNotImportCollection',
                  name=imported_name ) )

      return violations


   @classmethod
   def check_typing_annotations(
         cls,
         path: Path,
         file_text: str,
         report_tuple_keys: bool = True ) -> list[ tuple[ str, int, int, str ] ]:
      try:
         tree = ast.parse( file_text )
      except SyntaxError:
         return []

      violations: list[ tuple[ str, int, int, str ] ] = []
      violations.extend( cls.check_disallowed_collection_imports( path, tree ) )

      for node in ast.walk( tree ):
         if isinstance( node, ast.AnnAssign ):
            cls.report_disallowed_homogeneous_collections( violations, path, node.annotation )
            cls.report_date_tuples( violations, path, node.annotation )

            if report_tuple_keys:
               cls.report_tuple_dict_keys( violations, path, node.annotation )

            continue

         if not isinstance( node, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
            continue

         all_arguments = [
            *node.args.posonlyargs,
            *node.args.args,
            *node.args.kwonlyargs,
         ]

         for arg in all_arguments:
            if arg.arg in { 'self', 'cls' }:
               continue

            if arg.annotation is None:
               cls.add_violation(
                  violations,
                  path,
                  arg.lineno or node.lineno,
                  ( arg.col_offset or 0 ) + 1,
                  AppStringProvider.format(
                     'lint.messages.missingArgumentType',
                     name=arg.arg ) )
               continue

            if cls.annotation_uses_disallowed_object( arg.annotation ):
               cls.add_violation(
                  violations,
                  path,
                  arg.lineno or node.lineno,
                  ( arg.col_offset or 0 ) + 1,
                  AppStringProvider.format(
                     'lint.messages.objectArgumentType',
                     name=arg.arg ) )

            cls.report_disallowed_homogeneous_collections( violations, path, arg.annotation )
            cls.report_date_tuples( violations, path, arg.annotation )

            if report_tuple_keys:
               cls.report_tuple_dict_keys( violations, path, arg.annotation )

         if node.args.vararg is not None:
            if node.args.vararg.annotation is None:
               cls.add_violation(
                  violations,
                  path,
                  node.args.vararg.lineno or node.lineno,
                  ( node.args.vararg.col_offset or 0 ) + 1,
                  AppStringProvider.format(
                     'lint.messages.missingVarargType',
                     name=node.args.vararg.arg ) )
            else:
               cls.report_disallowed_homogeneous_collections(
                  violations,
                  path,
                  node.args.vararg.annotation )
               cls.report_date_tuples( violations, path, node.args.vararg.annotation )

               if report_tuple_keys:
                  cls.report_tuple_dict_keys( violations, path, node.args.vararg.annotation )

         if node.args.kwarg is not None:
            if node.args.kwarg.annotation is None:
               cls.add_violation(
                  violations,
                  path,
                  node.args.kwarg.lineno or node.lineno,
                  ( node.args.kwarg.col_offset or 0 ) + 1,
                  AppStringProvider.format(
                     'lint.messages.missingKwargType',
                     name=node.args.kwarg.arg ) )
            else:
               cls.report_disallowed_homogeneous_collections(
                  violations,
                  path,
                  node.args.kwarg.annotation )
               cls.report_date_tuples( violations, path, node.args.kwarg.annotation )

               if report_tuple_keys:
                  cls.report_tuple_dict_keys( violations, path, node.args.kwarg.annotation )

         if node.name == '__init__':
            if node.returns is None:
               cls.add_violation(
                  violations,
                  path,
                  node.lineno,
                  1,
                  AppStringProvider.format( 'lint.messages.missingInitReturn' ) )
            elif cls.annotation_uses_disallowed_object( node.returns ):
               cls.add_violation(
                  violations,
                  path,
                  node.returns.lineno or node.lineno,
                  ( node.returns.col_offset or 0 ) + 1,
                  AppStringProvider.format(
                     'lint.messages.objectReturnType',
                     name=node.name ) )
            cls.report_disallowed_homogeneous_collections( violations, path, node.returns )
            cls.report_date_tuples( violations, path, node.returns )

            if report_tuple_keys:
               cls.report_tuple_dict_keys( violations, path, node.returns )
         elif node.returns is None:
            cls.add_violation(
               violations,
               path,
               node.lineno,
               1,
               AppStringProvider.format(
                  'lint.messages.missingReturnType',
                  name=node.name ) )
         else:
            if cls.annotation_uses_disallowed_object( node.returns ):
               cls.add_violation(
                  violations,
                  path,
                  node.returns.lineno or node.lineno,
                  ( node.returns.col_offset or 0 ) + 1,
                  AppStringProvider.format(
                     'lint.messages.objectReturnType',
                     name=node.name ) )

            cls.report_disallowed_homogeneous_collections( violations, path, node.returns )
            cls.report_date_tuples( violations, path, node.returns )

            if report_tuple_keys:
               cls.report_tuple_dict_keys( violations, path, node.returns )

      return violations


   @classmethod
   def check_module_level_class_assignments(
         cls,
         path: Path,
         file_text: str ) -> list[ tuple[ str, int, int, str ] ]:
      try:
         tree = ast.parse( file_text )
      except SyntaxError:
         return []

      class_names = {
         node.name
         for node in tree.body
         if isinstance( node, ast.ClassDef )
      }
      violations: list[ tuple[ str, int, int, str ] ] = []

      for node in tree.body:
         targets = node.targets if isinstance( node, ast.Assign ) else []

         if isinstance( node, ast.AnnAssign ):
            targets = [ node.target ]

         for target in targets:
            if not isinstance( target, ast.Attribute ) or not isinstance( target.value, ast.Name ):
               continue

            if target.value.id not in class_names:
               continue

            cls.add_violation(
               violations,
               path,
               node.lineno,
               node.col_offset + 1,
               AppStringProvider.format(
                  'lint.messages.assignOutsideMethod',
                  owner=target.value.id,
                  name=target.attr )
            )

      return violations


   @classmethod
   def class_body_field_names( cls, node: ast.ClassDef ) -> set[ str ]:
      names: set[ str ] = set()

      for item in node.body:
         if isinstance( item, ast.AnnAssign ) and isinstance( item.target, ast.Name ):
            names.add( item.target.id )
            continue

         if not isinstance( item, ast.Assign ):
            continue

         for target in item.targets:
            names.update( cls.assigned_name_targets( target ) )

      return names


   @classmethod
   def assigned_name_targets( cls, target: ast.AST ) -> set[ str ]:
      if isinstance( target, ast.Name ):
         return { target.id }

      if isinstance( target, ( ast.Tuple, ast.List ) ):
         names: set[ str ] = set()

         for element in target.elts:
            names.update( cls.assigned_name_targets( element ) )

         return names

      return set()


   @classmethod
   def defined_class_fields(
         cls,
         node: ast.ClassDef,
         class_map: dict[ str, ast.ClassDef ],
         seen: set[ str ] ) -> set[ str ]:
      if node.name in seen:
         return set()

      seen.add( node.name )
      names = cls.class_body_field_names( node )

      for base in node.bases:
         if not isinstance( base, ast.Name ) or base.id not in class_map:
            continue

         names.update( cls.defined_class_fields( class_map[ base.id ], class_map, seen ) )

      return names


   @classmethod
   def instance_attribute_targets( cls, node: ast.AST ) -> list[ ast.Attribute ]:
      if isinstance( node, ast.Assign ):
         targets = node.targets
      elif isinstance( node, ( ast.AnnAssign, ast.AugAssign ) ):
         targets = [ node.target ]
      else:
         return []

      attributes: list[ ast.Attribute ] = []

      for target in targets:
         attributes.extend( cls.self_attribute_targets( target ) )

      return attributes


   @classmethod
   def self_attribute_targets( cls, target: ast.AST ) -> list[ ast.Attribute ]:
      if isinstance( target, ast.Attribute ) and isinstance( target.value, ast.Name ):
         if target.value.id == 'self':
            return [ target ]

         return []

      if isinstance( target, ( ast.Tuple, ast.List ) ):
         attributes: list[ ast.Attribute ] = []

         for element in target.elts:
            attributes.extend( cls.self_attribute_targets( element ) )

         return attributes

      return []


   @classmethod
   def method_instance_attributes( cls, node: ast.AST ) -> list[ ast.Attribute ]:
      attributes: list[ ast.Attribute ] = []

      for child in ast.iter_child_nodes( node ):
         if isinstance( child, ast.ClassDef ):
            continue

         attributes.extend( cls.instance_attribute_targets( child ) )
         attributes.extend( cls.method_instance_attributes( child ) )

      return attributes


   @classmethod
   def check_class_field_assignments(
         cls,
         path: Path,
         file_text: str ) -> list[ tuple[ str, int, int, str ] ]:
      try:
         tree = ast.parse( file_text )
      except SyntaxError:
         return []

      class_map = {
         node.name: node
         for node in ast.walk( tree )
         if isinstance( node, ast.ClassDef )
      }
      violations: list[ tuple[ str, int, int, str ] ] = []

      for node in class_map.values():
         defined = cls.defined_class_fields( node, class_map, set() )
         reported: set[ str ] = set()

         for item in node.body:
            if not isinstance( item, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
               continue

            for attribute in cls.method_instance_attributes( item ):
               if attribute.attr in defined or attribute.attr in reported:
                  continue

               reported.add( attribute.attr )
               cls.add_violation(
                  violations,
                  path,
                  attribute.lineno,
                  attribute.col_offset + 1,
                  AppStringProvider.format(
                     'lint.messages.defineBeforeAssign',
                     name=attribute.attr ),
               )

      return violations


   @classmethod
   def check_method_spacing(
         cls,
         path: Path,
         file_text: str,
         blank_lines_between_methods: int ) -> list[ tuple[ str, int, int, str ] ]:
      try:
         tree = ast.parse( file_text )
      except SyntaxError:
         return []

      lines = file_text.splitlines()
      violations: list[ tuple[ str, int, int, str ] ] = []

      for node in ast.walk( tree ):
         if not isinstance( node, ast.ClassDef ):
            continue

         methods = [
            item
            for item in node.body
            if isinstance( item, ( ast.FunctionDef, ast.AsyncFunctionDef ) )
         ]

         for previous, current in zip( methods, methods[ 1: ] ):
            previous_end_line = previous.end_lineno or previous.lineno
            current_start_line = cls.get_definition_start_line( current )
            blank_line_count = 0

            for line_number in range( previous_end_line + 1, current_start_line ):
               if lines[ line_number - 1 ].strip() == '':
                  blank_line_count += 1

            if blank_line_count == blank_lines_between_methods:
               continue

            cls.add_violation(
               violations,
               path,
               current_start_line,
               1,
               AppStringProvider.format(
                  'lint.messages.methodSpacing',
                  expected=blank_lines_between_methods,
                  found=blank_line_count )
            )

      return violations


   @classmethod
   def is_excluded_path( cls, path: Path, excluded_patterns: list[ str ] ) -> bool:
      relative_path = path.relative_to( cls.ROOT ).as_posix()

      if any( part in { '.git', '__pycache__', 'node_modules' } for part in path.parts ):
         return True

      for pattern in excluded_patterns:
         if fnmatch( relative_path, pattern ):
            return True

      return False


   @classmethod
   def get_significant_token(
         cls,
         tokens: list[ tokenize.TokenInfo ],
         start_index: int,
         step: int ) -> tokenize.TokenInfo | None:
      index = start_index

      while 0 <= index < len( tokens ):
         token = tokens[ index ]

         if token.type not in cls.SKIP_TOKEN_TYPES:
            return token

         index += step

      return None


   @classmethod
   def add_violation(
         cls,
         violations: list[ tuple[ str, int, int, str ] ],
         path: Path,
         line: int,
         column: int,
         message: str ) -> None:
      violations.append( ( cls.get_display_path( path ), line, column, message ) )


   @classmethod
   def build_char_positions(
         cls,
         text: str,
         start: tuple[ int, int ] ) -> list[ tuple[ int, int ] ]:
      line, column = start
      positions: list[ tuple[ int, int ] ] = []

      for character in text:
         positions.append( ( line, column ) )

         if character == '\n':
            line += 1
            column = 0

         else:
            column += 1

      return positions


   @classmethod
   def check_opening_spacing(
         cls,
         violations: list[ tuple[ str, int, int, str ] ],
         path: Path,
         positions: list[ tuple[ int, int ] ],
         text: str,
         index: int ) -> None:
      if index + 1 >= len( text ):
         return

      next_character = text[ index + 1 ]

      if next_character == cls.OPENERS[ text[ index ] ] or next_character.isspace():
         return

      line, column = positions[ index ]
      cls.add_violation(
         violations,
         path,
         line,
         column + 1,
         AppStringProvider.format(
            'lint.messages.missingSpaceAfter',
            token=text[ index ] )
      )


   @classmethod
   def check_closing_spacing(
         cls,
         violations: list[ tuple[ str, int, int, str ] ],
         path: Path,
         positions: list[ tuple[ int, int ] ],
         text: str,
         index: int ) -> None:
      if index == 0:
         return

      previous_character = text[ index - 1 ]

      if previous_character == cls.CLOSERS[ text[ index ] ] or previous_character.isspace():
         return

      line, column = positions[ index ]
      cls.add_violation(
         violations,
         path,
         line,
         column + 1,
         AppStringProvider.format(
            'lint.messages.missingSpaceBefore',
            token=text[ index ] )
      )


   @classmethod
   def skip_string_literal( cls, text: str, index: int ) -> int:
      quote_character = text[ index ]
      is_triple_quoted = text[ index:index + 3 ] == quote_character * 3

      if is_triple_quoted:
         index += 3

         while index < len( text ):
            if text[ index ] == '\\':
               index += 2
               continue

            if text[ index:index + 3 ] == quote_character * 3:
               return index + 3

            index += 1

         return len( text )

      index += 1

      while index < len( text ):
         if text[ index ] == '\\':
            index += 2
            continue

         if text[ index ] == quote_character:
            return index + 1

         index += 1

      return len( text )


   @classmethod
   def is_f_string_token( cls, token_string: str ) -> bool:
      prefix = []
      index = 0

      while index < len( token_string ) and token_string[ index ].isalpha():
         prefix.append( token_string[ index ] )
         index += 1

      return 'f' in ''.join( prefix ).lower()


   @classmethod
   def check_f_string_field(
         cls,
         violations: list[ tuple[ str, int, int, str ] ],
         path: Path,
         positions: list[ tuple[ int, int ] ],
         text: str,
         start_index: int ) -> int:
      stack = [ '{' ]
      index = start_index

      while index < len( text ):
         character = text[ index ]

         if character in { "'", '"' }:
            index = cls.skip_string_literal( text, index )
            continue

         if character in cls.OPENERS:
            cls.check_opening_spacing( violations, path, positions, text, index )
            stack.append( character )
            index += 1
            continue

         if character in cls.CLOSERS:
            cls.check_closing_spacing( violations, path, positions, text, index )

            if stack and stack[ -1 ] == cls.CLOSERS[ character ]:
               stack.pop()
               index += 1

               if not stack:
                  return index

               continue

         index += 1

      return index


   @classmethod
   def check_f_string_token(
         cls,
         path: Path,
         token: tokenize.TokenInfo ) -> list[ tuple[ str, int, int, str ] ]:
      if token.type != tokenize.STRING or not cls.is_f_string_token( token.string ):
         return []

      positions = cls.build_char_positions( token.string, token.start )
      violations: list[ tuple[ str, int, int, str ] ] = []
      index = 0

      while index < len( token.string ):
         if token.string[ index ] != '{':
            index += 1
            continue

         if index + 1 < len( token.string ) and token.string[ index + 1 ] == '{':
            index += 2
            continue

         cls.check_opening_spacing( violations, path, positions, token.string, index )
         index = cls.check_f_string_field( violations, path, positions, token.string, index + 1 )

      return violations


   @classmethod
   def check_file(
         cls,
         path: Path,
         blank_lines_between_methods: int,
         enforce_typing: bool,
         report_tuple_keys: bool = True ) -> list[ tuple[ str, int, int, str ] ]:
      file_text = path.read_text()
      tokens = [
         token
         for token in tokenize.tokenize( BytesIO( file_text.encode() ).readline )
         if token.type != tokenize.ENDMARKER
      ]
      violations = cls.check_method_spacing( path, file_text, blank_lines_between_methods )
      violations.extend( cls.check_module_level_class_assignments( path, file_text ) )
      violations.extend( cls.check_class_field_assignments( path, file_text ) )

      if enforce_typing:
         violations.extend( cls.check_typing_annotations( path, file_text, report_tuple_keys ) )

      for index, token in enumerate( tokens ):
         if token.type == tokenize.STRING:
            violations.extend( cls.check_f_string_token( path, token ) )
            continue

         if token.type != tokenize.OP:
            continue

         if token.string in cls.OPENERS:
            next_token = cls.get_significant_token( tokens, index + 1, 1 )

            if next_token == None:
               continue

            if next_token.type == tokenize.OP and next_token.string == cls.OPENERS[ token.string ]:
               continue

            if next_token.start[ 0 ] == token.end[ 0 ] and next_token.start[ 1 ] == token.end[ 1 ]:
               cls.add_violation(
                  violations,
                  path,
                  token.start[ 0 ],
                  token.start[ 1 ] + 1,
                  AppStringProvider.format(
                     'lint.messages.missingSpaceAfter',
                     token=token.string )
               )

         elif token.string in cls.CLOSERS:
            previous_token = cls.get_significant_token( tokens, index - 1, -1 )

            if previous_token == None:
               continue

            if previous_token.type == tokenize.OP and previous_token.string == cls.CLOSERS[ token.string ]:
               continue

            if previous_token.end[ 0 ] == token.start[ 0 ] and previous_token.end[ 1 ] == token.start[ 1 ]:
               cls.add_violation(
                  violations,
                  path,
                  token.start[ 0 ],
                  token.start[ 1 ] + 1,
                  AppStringProvider.format(
                     'lint.messages.missingSpaceBefore',
                     token=token.string )
               )

      return violations


   @classmethod
   def main( cls ) -> int:
      style_config = cls.load_style_config()
      excluded_patterns = style_config.get( 'exclude', [] )
      tuple_dict_key_exclude = style_config.get( 'tuple_dict_key_exclude', [] )
      blank_lines_between_methods = style_config.get( 'blank_lines_between_methods', 2 )
      enforce_typing = style_config.get( 'enforce_typing', True )
      violations: list[ tuple[ str, int, int, str ] ] = []

      for path in sorted( cls.ROOT.rglob( '*.py' ) ):
         if cls.is_excluded_path( path, excluded_patterns ):
            continue

         violations.extend(
            cls.check_file(
               path,
               blank_lines_between_methods,
               enforce_typing,
               not cls.is_excluded_path( path, tuple_dict_key_exclude ) ) )

      if not violations:
         return 0

      for path, line, column, message in violations:
         print( AppStringProvider.format(
            'lint.messages.location',
            path=path,
            line=line,
            column=column,
            message=message ) )

      print( AppStringProvider.format(
         'lint.messages.foundHouseStyleViolations',
         count=len( violations ) ) )

      return 1


if __name__ == '__main__':
   raise SystemExit( PythonHouseStyle.main() )
