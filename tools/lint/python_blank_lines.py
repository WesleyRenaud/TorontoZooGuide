from __future__ import annotations


class PythonBlankLines():
   @classmethod
   def is_blank_line( cls, line: str ) -> bool:
      return line.strip() == ''


   @classmethod
   def count_blank_lines(
         cls,
         lines: list[ str ],
         start_line: int,
         end_line: int ) -> int:
      return len( [
         line_number
         for line_number in range( start_line, end_line )
         if cls.is_blank_line( lines[ line_number - 1 ] )
      ] )


   @classmethod
   def count_blank_lines_after(
         cls,
         lines: list[ str ],
         line: int ) -> int:
      next_line = line + 1

      while next_line <= len( lines ) and cls.is_blank_line( lines[ next_line - 1 ] ):
         next_line += 1

      return next_line - line - 1


   @classmethod
   def count_blank_lines_before(
         cls,
         lines: list[ str ],
         line: int ) -> int:
      previous_line = line - 1

      while previous_line >= 1 and cls.is_blank_line( lines[ previous_line - 1 ] ):
         previous_line -= 1

      return line - previous_line - 1
