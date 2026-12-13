from __future__ import annotations

from datetime import date

from .animal_catalogue import AnimalCatalogue
from .animal_detail_image import AnimalDetailImage
from api.animals.domain.animal_species_exhibit import AnimalSpeciesExhibit
from api.animals.domain.temporary_off_display_animal import TemporaryOffDisplayAnimal
from api.animals.search.species_exhibit_key import SpeciesExhibitKey
from api.animals.status.animal_viewing_alert import AnimalViewingAlert
from api.app_string_provider import AppStringProvider
from api.models import Update
from api.shared.date_span import DateSpan
from api.shared.date_values import DateValues
from api.shared.text_values import TextValues
from api.updates.domain.update_type import UpdateType
from .check_report import CheckReport
from .exhibit_name import ExhibitName
from .paths import Paths
from .website_page import WebsitePage


class ClosureViewingAlert():
   PLACE_WORDS = frozenset( {
      'bathroom',
      'bistro',
      'cafe',
      'elevator',
      'kiosk',
      'lodge',
      'restaurant',
      'restroom',
      'shop',
      'station',
      'washroom',
   } )
   PLACE_ACCENTS = str.maketrans( {
      'á': 'a',
      'é': 'e',
      'è': 'e',
      'ê': 'e',
   } )
   species: str
   exhibit: str
   off_display: bool
   scope: str
   title: str
   description: str
   start: date
   end: date | None
   message: str
   replacing: bool


   def __init__(
         self,
         species: str,
         exhibit: str,
         off_display: bool,
         scope: str,
         title: str,
         description: str,
         start: date,
         end: date | None,
         replacing: bool ) -> None:
      self.species = species
      self.exhibit = exhibit
      self.off_display = off_display
      self.scope = scope
      self.title = title
      self.description = description
      self.start = start
      self.end = end
      self.message = ''
      self.replacing = replacing


   def sort_key( self ) -> SpeciesExhibitKey:
      return SpeciesExhibitKey.from_values( self.species, self.exhibit )


   def closed_scopes(
         self,
         off_display: list[ TemporaryOffDisplayAnimal ],
         today: date ) -> list[ str ]:
      return [
         animal.viewing_scope
         for animal in off_display
         if animal.species == self.species
         and animal.exhibit == self.exhibit
         and animal.covers( today )
         and animal.viewing_scope != ''
      ]


   def current( self, stored: list[ AnimalViewingAlert ] ) -> AnimalViewingAlert | None:
      for alert in stored:
         if alert.species == self.species and alert.exhibit == self.exhibit:
            return alert

      return None


   def matches( self, stored: list[ AnimalViewingAlert ] ) -> bool:
      current = self.current( stored )

      if current == None:
         return False

      return (
         current.message == self.message
         and DateValues.parse_date_value( current.start_date ) == self.start
         and DateValues.parse_date_value( current.end_date ) == self.end
      )


   def needs_save( self, stored: list[ AnimalViewingAlert ] ) -> bool:
      return not self.matches( stored )


   def extends( self, stored: list[ AnimalViewingAlert ] ) -> bool:
      current = self.current( stored )

      if current == None:
         return False

      previous_end = DateValues.parse_date_value( current.end_date )
      return (
         current.message == self.message
         and DateValues.parse_date_value( current.start_date ) == self.start
         and previous_end != None
         and self.end != None
         and previous_end < self.end
      )


   def extended_line( self ) -> str:
      when = (
         DateValues.format_display_date_value( self.end )
         + CheckReport.text( 'checks.period' )
      )
      return CheckReport.text( 'checks.extendedViewingAlertThrough' ) + when


   @classmethod
   def detail_line(
         cls,
         species: str,
         exhibit: str,
         details: list[ str ] ) -> str:
      rows = [
         AppStringProvider.format(
            'format.middleDotPair',
            first=species,
            second=exhibit,
         ),
      ]
      photo = AnimalDetailImage.source( exhibit, species )

      if ( Paths.ROOT / photo ).is_file():
         rows.append( CheckReport.detail_item( CheckReport.text( 'checks.photo' ) + photo ) )

      for detail in details:
         rows.append( CheckReport.detail_item( detail ) )

      return CheckReport.join_lines( rows )


   def line( self, stored: list[ AnimalViewingAlert ] ) -> str:
      details = [ self.action( stored ) ]

      if not self.extends( stored ):
         details.append( self.message )

      return self.detail_line( self.species, self.exhibit, details )


   def action( self, stored: list[ AnimalViewingAlert ] ) -> str:
      if self.extends( stored ):
         return self.extended_line()

      if self.current( stored ) == None:
         return CheckReport.text( 'checks.setViewingAlert' )

      return CheckReport.text( 'checks.updatedViewingAlert' )


   @classmethod
   def removal_line( cls, alert: AnimalViewingAlert ) -> str:
      return cls.detail_line(
         alert.species,
         alert.exhibit,
         [
            CheckReport.text( 'checks.removedViewingAlert' ),
            alert.message,
         ],
      )


   @classmethod
   def without_closure(
         cls,
         stored: list[ AnimalViewingAlert ],
         chosen: list[ ClosureViewingAlert ],
         today: date ) -> list[ AnimalViewingAlert ]:
      kept = {
         ( alert.species, alert.exhibit )
         for alert in chosen
      }
      return [
         alert
         for alert in stored
         if ( alert.species, alert.exhibit ) not in kept
         and DateValues.is_date_in_range( today, alert.start_date, alert.end_date )
      ]


   @classmethod
   def place_word( cls, word: str ) -> str:
      return word.strip( '.,;:!?)"\'' ).translate( cls.PLACE_ACCENTS )


   @classmethod
   def following_word( cls, haystack: str, end: int ) -> str:
      rest = haystack[ end: ].lstrip( ' ' )

      if rest == '':
         return ''

      return cls.place_word( rest.split( ' ', 1 )[ 0 ] )


   @classmethod
   def names_animal( cls, haystack: str, needle: str ) -> bool:
      start = 0

      while True:
         index = haystack.find( needle, start )

         if index < 0:
            return False

         if cls.following_word( haystack, index + len( needle ) ) not in cls.PLACE_WORDS:
            return True

         start = index + len( needle )


   @classmethod
   def names_species( cls, text: str, species: str ) -> bool:
      key = AnimalCatalogue.comparison_key( species, False )
      haystack = TextValues.spaced( WebsitePage.normalize_name( text ) )
      return (
         cls.names_animal( haystack, TextValues.spaced( key ) )
         or cls.names_animal( haystack, TextValues.spaced( TextValues.plural( key ) ) )
      )


   @classmethod
   def exhibits_for(
         cls,
         species: str,
         exhibits: list[ str ],
         off_display: list[ TemporaryOffDisplayAnimal ],
         today: date ) -> list[ str ]:
      current = [
         animal.exhibit
         for animal in off_display
         if animal.species == species and animal.covers( today )
      ]

      if len( current ) == 1:
         return current

      if len( exhibits ) == 1:
         return exhibits

      return []


   @classmethod
   def off_display_animal(
         cls,
         species: str,
         exhibit: str,
         off_display: list[ TemporaryOffDisplayAnimal ],
         today: date ) -> TemporaryOffDisplayAnimal | None:
      for animal in off_display:
         if (
            animal.species == species
            and animal.exhibit == exhibit
            and animal.covers( today )
         ):
            return animal

      return None


   @classmethod
   def closure_end( cls, update: Update ) -> date:
      if not update.end_date:
         return date.max

      return DateValues.parse_date_value( update.end_date ) or date.max


   @classmethod
   def window( cls, update: Update ) -> DateSpan | None:
      if update.update_type != UpdateType.CLOSURE.value or not update.start_date:
         return None

      start = DateValues.parse_date_value( update.start_date )

      if start == None:
         return None

      end = DateValues.parse_date_value( update.end_date ) if update.end_date else None
      return DateSpan( start=start, end=end )


   @classmethod
   def matched(
         cls,
         text: str,
         placements: list[ AnimalSpeciesExhibit ],
         off_display: list[ TemporaryOffDisplayAnimal ],
         today: date ) -> list[ AnimalSpeciesExhibit ]:
      found = []

      for species in dict.fromkeys(
         placement.species
         for placement in placements
         if cls.names_species( text, placement.species )
      ):
         exhibits = [
            placement.exhibit
            for placement in placements
            if placement.species == species
         ]
         mentioned = ExhibitName.mentioned_in( text, exhibits )

         for exhibit in mentioned or cls.exhibits_for( species, exhibits, off_display, today ):
            found.append( AnimalSpeciesExhibit( species=species, exhibit=exhibit ) )

      return found


   @classmethod
   def for_animal(
         cls,
         update: Update,
         species: str,
         exhibit: str,
         start: date,
         end: date | None,
         off_display: list[ TemporaryOffDisplayAnimal ],
         today: date,
         replacing: bool ) -> ClosureViewingAlert:
      animal = cls.off_display_animal( species, exhibit, off_display, today )
      scope = ''

      if animal != None:
         scope = animal.viewing_scope or ''

      return cls(
         species,
         exhibit,
         animal != None,
         scope,
         update.title,
         update.description,
         start,
         end,
         replacing,
      )


   @classmethod
   def replace(
         cls,
         alerts: list[ ClosureViewingAlert ],
         alert: ClosureViewingAlert ) -> None:
      for index, existing in enumerate( alerts ):
         if existing.species == alert.species and existing.exhibit == alert.exhibit:
            alerts[ index ] = alert
            return

      alerts.append( alert )


   @classmethod
   def choose(
         cls,
         closures: list[ Update ],
         placements: list[ AnimalSpeciesExhibit ],
         off_display: list[ TemporaryOffDisplayAnimal ],
         stored: list[ AnimalViewingAlert ],
         today: date ) -> list[ ClosureViewingAlert ]:
      replacing = {
         AnimalSpeciesExhibit( species=alert.species, exhibit=alert.exhibit )
         for alert in stored
      }
      chosen: list[ ClosureViewingAlert ] = []

      for update in sorted(
         closures,
         key=lambda update: ( cls.closure_end( update ), update.title.casefold() ),
      ):
         window = cls.window( update )

         if window == None:
            continue

         start, end = window.start, window.end
         text = TextValues.beside( update.title, update.description )

         for place in cls.matched( text, placements, off_display, today ):
            cls.replace( chosen, cls.for_animal(
               update,
               place.species,
               place.exhibit,
               start,
               end,
               off_display,
               today,
               place in replacing,
            ) )

      return sorted( chosen, key=lambda alert: alert.sort_key() )
