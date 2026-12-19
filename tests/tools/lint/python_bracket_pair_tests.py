from __future__ import annotations

from tools.lint.python_bracket_pair import PythonBracketPair


def Test_Openers_TestEachBracket_ExpectMatchingCloser() -> None:
   assert PythonBracketPair.OPENERS == {
      '(': ')',
      '[': ']',
      '{': '}'
   }


def Test_Closers_TestEachBracket_ExpectMatchingOpener() -> None:
   assert PythonBracketPair.CLOSERS == {
      ')': '(',
      ']': '[',
      '}': '{'
   }
