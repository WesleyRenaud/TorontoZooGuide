from __future__ import annotations

from tools.lint.class_family import ClassFamily
from tools.lint.class_neighbours import ClassNeighbours
from tools.lint.class_parents import ClassParents
from tools.lint.method_definition import MethodDefinition
from tools.lint.method_references import MethodReferences


class PythonUnusedMethodUsage():
   @classmethod
   def neighbours_of(
         cls,
         name: str,
         neighbours: list[ ClassNeighbours ] ) -> set[ str ]:
      for entry in neighbours:
         if entry.class_name == name:
            return entry.neighbour_names

      return set()


   @classmethod
   def class_neighbours( cls, class_parents: list[ ClassParents ] ) -> list[ ClassNeighbours ]:
      neighbours = [
         ClassNeighbours( entry.class_name, set() )
         for entry in class_parents
      ]
      class_names = { entry.class_name for entry in class_parents }

      for entry in class_parents:
         for parent_name in entry.parent_names:
            if parent_name in class_names:
               cls.neighbours_of( entry.class_name, neighbours ).add( parent_name )
               cls.neighbours_of( parent_name, neighbours ).add( entry.class_name )

      return neighbours


   @classmethod
   def connected_classes(
         cls,
         name: str,
         neighbours: list[ ClassNeighbours ] ) -> set[ str ]:
      family: set[ str ] = set()
      pending = [ name ]

      while pending:
         current = pending.pop()

         if current in family:
            continue

         family.add( current )
         pending.extend( cls.neighbours_of( current, neighbours ) )

      return family


   @classmethod
   def class_families( cls, class_parents: list[ ClassParents ] ) -> list[ ClassFamily ]:
      neighbours = cls.class_neighbours( class_parents )

      return [
         ClassFamily(
            entry.class_name,
            cls.connected_classes( entry.class_name, neighbours ) )
         for entry in class_parents
      ]


   @classmethod
   def family_members(
         cls,
         class_name: str,
         families: list[ ClassFamily ] ) -> set[ str ]:
      for family in families:
         if family.class_name == class_name:
            return family.member_names

      return set()


   @classmethod
   def is_method_used(
         cls,
         method: MethodDefinition,
         references: MethodReferences,
         families: list[ ClassFamily ] ) -> bool:
      if method.name in references.unqualified:
         return True

      return any(
         method.name in references.qualified.get( class_name, set() )
         for class_name in cls.family_members( method.class_name, families ) )
