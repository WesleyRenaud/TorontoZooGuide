from __future__ import annotations

from io import BytesIO
import tokenize

from tools.lint.python_significant_token import PythonSignificantToken


def _tokens( source: str ) -> list[ tokenize.TokenInfo ]:
   return [
      token
      for token in tokenize.tokenize( BytesIO( source.encode() ).readline )
      if token.type != tokenize.ENDMARKER
   ]


def _index_of( tokens: list[ tokenize.TokenInfo ], token_string: str ) -> int:
   return [ token.string for token in tokens ].index( token_string )


def Test_GetSignificantToken_TestCodeToken_ExpectSameToken() -> None:
   tokens = _tokens( 'x = ( 1 )\n' )
   index = _index_of( tokens, '(' )

   assert PythonSignificantToken.get_significant_token( tokens, index, 1 ) == tokens[ index ]


def Test_GetSignificantToken_TestForwardOverCommentAndNewline_ExpectNextCodeToken() -> None:
   tokens = _tokens( '(  # note\n   1 )\n' )

   next_token = PythonSignificantToken.get_significant_token( tokens, 3, 1 )

   assert next_token.string == '1'


def Test_GetSignificantToken_TestBackwardOverIndentAndNewline_ExpectPreviousCodeToken() -> None:
   tokens = _tokens( '(\n   1 )\n' )
   index = _index_of( tokens, ')' )

   previous_token = PythonSignificantToken.get_significant_token( tokens, index - 1, -1 )

   assert previous_token.string == '1'


def Test_GetSignificantToken_TestForwardPastEnd_ExpectNone() -> None:
   tokens = _tokens( 'x = ()\n' )

   assert PythonSignificantToken.get_significant_token( tokens, len( tokens ), 1 ) == None


def Test_GetSignificantToken_TestBackwardBeforeStart_ExpectNone() -> None:
   tokens = _tokens( 'x = 1\n' )

   assert PythonSignificantToken.get_significant_token( tokens, -1, -1 ) == None
