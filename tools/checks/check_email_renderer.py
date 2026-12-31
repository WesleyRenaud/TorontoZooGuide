from __future__ import annotations

from html import escape
from pathlib import Path
import re

from api.app_string_provider import AppStringProvider
from api.shared.date_values import DateValues
from .category import Category
from .check_exit_code import CheckExitCode
from .check_report_parser import CheckReportParser
from .color_token import ColorToken
from .color_tokens import ColorTokens
from .count import Count
from .detail_item import DetailItem
from .email_image import EmailImage
from .email_template_renderer import EmailTemplateRenderer
from .embedded_html import EmbeddedHtml
from .exhibit_region_colors import ExhibitRegionColors
from .font_tokens import FontTokens
from .paths import Paths
from .photo_and_details import PhotoAndDetails
from .report import Report
from .section import Section
from .status_copy import StatusCopy
from .website_page import WebsitePage


class CheckEmailRenderer():
   @classmethod
   def markup( cls, name: str, **params: object ) -> str:
      values: dict[ str, object ] = {
         'font': FontTokens.font( 'font-family-email' ),
         'green': ColorTokens.color( ColorToken.BRAND_PRIMARY ),
         'green_dark': ColorTokens.color( ColorToken.BRAND_PRIMARY_DARK ),
         'green_muted': ColorTokens.color( ColorToken.BRAND_PRIMARY_MUTED ),
         'green_highlight': ColorTokens.color( ColorToken.BRAND_ACCENT ),
         'leaf_edge': ColorTokens.color( ColorToken.BORDER_LEAF ),
         'text': ColorTokens.color( ColorToken.TEXT_PRIMARY ),
         'panel': ColorTokens.color( ColorToken.SURFACE_PANEL ),
         'white': ColorTokens.color( ColorToken.WHITE ),
         'danger': ColorTokens.color( ColorToken.DANGER ),
         'danger_soft': ColorTokens.color( ColorToken.DANGER_SOFT ),
      }
      values.update( params )
      return EmailTemplateRenderer.render( name, **values )


   @classmethod
   def check_kind( cls, check: str ) -> str:
      return AppStringProvider.reports()[ check ][ 'kind' ]


   @classmethod
   def text( cls, value: str ) -> str:
      return escape( value, quote=True )


   @classmethod
   def status_copy(
         cls,
         exit_code: int,
         error_count: int | None,
         fixed_count: int,
         fixes_not_merged: bool = False ) -> StatusCopy:
      if exit_code == CheckExitCode.COULD_NOT_FINISH or error_count is None:
         raise RuntimeError

      if fixes_not_merged:
         summary = AppStringProvider.format( 'checks.status.fixesNotMerged' )
         headline_color = ColorTokens.color( ColorToken.DANGER )
      elif error_count == 0:
         summary = AppStringProvider.format( 'checks.status.websiteMatches' )
         headline_color = ColorTokens.color( ColorToken.BRAND_PRIMARY )
      else:
         summary = AppStringProvider.format( 'checks.status.differ' )
         headline_color = ColorTokens.color( ColorToken.DANGER )

      if error_count == 0 and fixed_count == 0:
         headline = AppStringProvider.format( 'checks.status.noneDetected' )
      elif error_count == 0:
         headline = CheckReportParser.format_detected( fixed_count, fixed_count )
      else:
         headline = CheckReportParser.format_detected( error_count + fixed_count, fixed_count )

      return StatusCopy(
         headline_color=headline_color,
         headline=headline,
         summary=summary,
      )


   @classmethod
   def count_kinds( cls ) -> dict[ str, list[ str ] ]:
      return {
         cls.check_kind( 'zooHours' ): [
            cls.check_kind( 'zooHours' ),
         ],
         AppStringProvider.format( 'site.nav.animals' ): [
            cls.check_kind( 'animalList' ),
            cls.check_kind( 'closureOffDisplay' ),
            cls.check_kind( 'closureViewingAlert' ),
            cls.check_kind( 'seasonalOffDisplay' ),
            cls.check_kind( 'temporaryOffDisplay' ),
            cls.check_kind( 'viewingHours' ),
         ],
         AppStringProvider.format( 'reports.closureUpdate.section' ): [
            cls.check_kind( 'closureUpdate' ),
         ],
         AppStringProvider.format( 'checks.countNames.exhibits' ): [
            cls.check_kind( 'seasonalExhibit' ),
            cls.check_kind( 'temporaryExhibit' ),
         ],
         AppStringProvider.format( 'map.filter.attractions' ): [
            cls.check_kind( 'seasonalAttraction' ),
            cls.check_kind( 'attractionList' ),
            cls.check_kind( 'attractionWindow' ),
            cls.check_kind( 'temporaryAttraction' ),
         ],
         AppStringProvider.format( 'reports.zooEvent.section' ): [
            cls.check_kind( 'zooEvent' ),
         ],
         AppStringProvider.format( 'site.nav.wildEncounters' ): [
            cls.check_kind( 'wildEncounter' ),
         ],
         AppStringProvider.format( 'reports.guardiansTalk.section' ): [
            cls.check_kind( 'guardiansTalk' ),
         ],
         AppStringProvider.format( 'checks.countNames.zoomobile' ): [
            cls.check_kind( 'stationClosure' ),
            cls.check_kind( 'zoomobileRoute' ),
         ],
         AppStringProvider.format( 'map.filterTypes.restaurant' ): [
            cls.check_kind( 'seasonalRestaurant' ),
            cls.check_kind( 'restaurantList' ),
            cls.check_kind( 'restaurantWindow' ),
            cls.check_kind( 'temporaryRestaurant' ),
         ],
         AppStringProvider.format( 'map.filterTypes.restroom' ): [
            cls.check_kind( 'restroom' ),
         ],
         AppStringProvider.format( 'map.filterTypes.giftShop' ): [
            cls.check_kind( 'seasonalGiftShop' ),
            cls.check_kind( 'giftShopList' ),
            cls.check_kind( 'giftShopWindow' ),
            cls.check_kind( 'temporaryGiftShop' ),
         ],
         AppStringProvider.format( 'map.filterTypes.drinkingFountain' ): [
            cls.check_kind( 'seasonalDrinkingFountain' ),
         ],
      }


   @classmethod
   def issue_total( cls, label: str, sections: list[ Section ] ) -> int:
      kinds = cls.count_kinds().get( label, [] )
      return sum(
         category.count
         for section in sections
         if section.kind in kinds
         for category in section.categories
      )


   @classmethod
   def count_total( cls, count: Count, sections: list[ Section ] ) -> int:
      return max( count.count, cls.issue_total( count.label, sections ) )


   @classmethod
   def count_cell( cls, label: str, count: int, all_fixed: bool ) -> str:
      clear = all_fixed
      return cls.markup(
         'count_cell',
         label=cls.text( label ),
         count=cls.text( str( count ) ),
         number_color=(
            ColorTokens.color( ColorToken.BRAND_PRIMARY )
            if clear
            else ColorTokens.color( ColorToken.DANGER )
         ),
         background=(
            ColorTokens.color( ColorToken.WHITE )
            if clear
            else ColorTokens.color( ColorToken.DANGER_SOFT )
         ),
         edge=(
            ColorTokens.color( ColorToken.BORDER_LEAF )
            if clear
            else ColorTokens.color( ColorToken.DANGER )
         ),
      )


   @classmethod
   def count_row( cls, counts: list[ Count ], sections: list[ Section ] ) -> str:
      cells = ''.join(
         cls.count_cell(
            count.label,
            cls.count_total( count, sections ),
            count.count == 0,
         )
         for count in counts
      )

      if len( counts ) < 2:
         cells += cls.markup( 'blank_count_cell' )

      return cls.markup( 'row', cells=cells )


   @classmethod
   def count_grid( cls, report: Report ) -> str:
      rows = []
      row: list[ Count ] = []

      for count in report.counts:
         row.append( count )

         if len( row ) < 2:
            continue

         rows.append( cls.count_row( row, report.sections ) )
         row = []

      if row:
         rows.append( cls.count_row( row, report.sections ) )

      return cls.markup( 'count_grid', rows=''.join( rows ) )


   @classmethod
   def detail_text( cls, detail: str ) -> str:
      label, separator, value = detail.partition( ': ' )

      if not separator:
         return cls.text( detail )

      return cls.markup(
         'detail_label',
         label=cls.text( label ),
         separator=separator,
         value=cls.text( value ),
      )


   @classmethod
   def exhibit_pill( cls, exhibit: str ) -> str:
      colors = ExhibitRegionColors.place_colors( exhibit )
      safe = cls.text( exhibit )
      return cls.markup(
         'exhibit_pill',
         exhibit=safe,
         background=colors.background,
         foreground=colors.foreground,
      )


   @classmethod
   def item_label( cls, title: str ) -> str:
      name, subtitle, description = title.partition(
         AppStringProvider.format( 'format.subtitleSeparator' )
      )

      if subtitle != '':
         return cls.markup(
            'item_subtitle',
            label=cls.text( name ),
            description=cls.text( description ),
         )

      species, separator, exhibit = title.rpartition(
         AppStringProvider.format( 'format.middleDotJoin' )
      )

      if separator == '':
         return cls.text( title )

      colors = ExhibitRegionColors.place_colors( exhibit )
      name = f'<span style="color:{ colors.foreground };">{ cls.text( species ) }</span>'
      return f'{ name }{ separator }{ cls.exhibit_pill( exhibit ) }'


   @classmethod
   def detail_rows( cls, item: DetailItem ) -> str:
      rows = [
         cls.markup(
            'row',
            cells=cls.markup( 'item_title', label=cls.item_label( item.title ) ),
         )
      ]

      for detail in item.details:
         rows.append(
            cls.markup(
               'row',
               cells=cls.markup( 'detail_line', detail=cls.detail_text( detail ) ),
            )
         )

      return ''.join( rows )


   @classmethod
   def local_image( cls, photo: str ) -> Path:
      return Paths.ROOT / photo


   @classmethod
   def image_src( cls, photo: str ) -> str:
      if WebsitePage.is_absolute( photo ):
         return photo

      return cls.local_image( photo ).as_uri()


   @classmethod
   def embed_local_images( cls, html: str ) -> EmbeddedHtml:
      sources = re.findall( r'src="(file:[^"]+)"', html )
      images = [ EmailImage.from_file_uri( src ) for src in sources ]
      web_sources = re.findall( r'src="(https?://[^"]+)"', html )
      images.extend( EmailImage.from_url( src ) for src in web_sources )
      sources.extend( web_sources )

      for src, image in zip( sources, images, strict=True ):
         html = html.replace( f'src="{ src }"', f'src="{ image.src() }"', 1 )

      return EmbeddedHtml( html=html, images=images )


   @classmethod
   def photo_and_details( cls, details: list[ str ] ) -> PhotoAndDetails:
      prefix = AppStringProvider.format( 'checks.photo' )
      photo = ''
      rest: list[ str ] = []

      for detail in details:
         if photo == '' and detail.startswith( prefix ):
            photo = detail[ len( prefix ): ]
            continue

         rest.append( detail )

      return PhotoAndDetails( photo, rest )


   @classmethod
   def photo_markup( cls, photo: str, alt: str, border: str ) -> str:
      values = {
         'src': cls.text( cls.image_src( photo ) ),
         'alt': cls.text( alt ),
      }
      name = 'animal_photo'

      if photo.startswith( ( 'images/details/exhibits/', 'images/details/regions/' ) ):
         name = 'detail_icon'
      else:
         values[ 'border' ] = border

      return cls.markup( name, **values )


   @classmethod
   def corrected_animal_rows( cls, item: DetailItem ) -> str:
      species, separator, exhibit = item.title.rpartition(
         AppStringProvider.format( 'format.middleDotJoin' )
      )

      if separator == '':
         alt = item.title
         border = ColorTokens.color( ColorToken.TEXT_PRIMARY )
      else:
         alt = species
         border = ExhibitRegionColors.place_colors( exhibit ).foreground

      label = cls.item_label( item.title )
      photo_url, details = cls.photo_and_details( item.details )
      photo = ''

      if photo_url != '':
         photo = cls.photo_markup( photo_url, alt, border )

      return cls.markup(
         'row',
         cells=cls.markup(
            'corrected_animal',
            photo=photo,
            label=label,
            details=''.join(
               cls.markup( 'corrected_detail', detail=cls.detail_text( detail ) )
               for detail in details
            ),
         ),
      )


   @classmethod
   def rows_for( cls, category_title: str, item: DetailItem ) -> str:
      photo, _details = cls.photo_and_details( item.details )

      if photo != '' or (
         AppStringProvider.format( 'format.middleDotJoin' ) in item.title
         and cls.fixed_category( category_title )
      ):
         return cls.corrected_animal_rows( item )

      return cls.detail_rows( item )


   @classmethod
   def fixed_category( cls, title: str ) -> bool:
      return title in (
         AppStringProvider.format( 'checks.closureOffDisplayEndingWithinTheMonth' ),
         AppStringProvider.format( 'checks.offForSeasonWebsiteOnly' ),
         AppStringProvider.format( 'checks.offForSeasonAppOnly' ),
         AppStringProvider.format( 'checks.temporaryOffDisplayAppOnly' ),
         AppStringProvider.format( 'checks.temporaryOffDisplayOnWebsiteAndInApp' ),
         AppStringProvider.format( 'checks.temporaryOffDisplayWebsiteOnly' ),
      )


   @classmethod
   def recorded_fix( cls, category: Category ) -> bool:
      phrases = (
         AppStringProvider.format( 'checks.extendedClosedForSeasonThrough' ),
         AppStringProvider.format( 'checks.extendedOpenForSeasonThrough' ),
         AppStringProvider.format( 'checks.extendedScheduleThrough' ),
         AppStringProvider.format( 'checks.extendedUpdateThrough' ),
         AppStringProvider.format( 'checks.setUpdateFor' ),
         AppStringProvider.format( 'checks.setUpdateFrom' ),
         AppStringProvider.format( 'checks.endedUpdate' ),
         AppStringProvider.format( 'checks.extendedRestroomThrough' ),
         AppStringProvider.format( 'checks.extendedTemporaryClosureThrough' ),
         AppStringProvider.format( 'checks.extendedRestroomAlertThrough' ),
         AppStringProvider.format( 'checks.setRestroomFrom' ),
         AppStringProvider.format( 'checks.setTemporaryClosureFrom' ),
         AppStringProvider.format( 'checks.setRestroomAlertFrom' ),
         AppStringProvider.format( 'checks.openedRestroom' ),
         AppStringProvider.format( 'checks.openedTemporaryClosure' ),
         AppStringProvider.format( 'checks.openedStation' ),
         AppStringProvider.format( 'checks.setStationFrom' ),
         AppStringProvider.format( 'checks.setRouteTo' ),
         AppStringProvider.format( 'checks.extendedStationThrough' ),
         AppStringProvider.format( 'checks.removedRestroomAlert' ),
         AppStringProvider.format( 'checks.setClosedForSeasonFrom' ),
         AppStringProvider.format( 'checks.setOpenForSeason' ),
         AppStringProvider.format( 'checks.setOpenForSeasonFrom' ),
         AppStringProvider.format( 'checks.setScheduleFrom' ),
         AppStringProvider.format( 'checks.setScheduleFor' ),
         AppStringProvider.format( 'checks.removedHours' ),
         AppStringProvider.format( 'checks.removedSchedule' ),
         AppStringProvider.format( 'checks.removedViewingAlert' ),
         AppStringProvider.format( 'checks.removedZooEvent' ),
         AppStringProvider.format( 'checks.addedZooEvent' ),
         AppStringProvider.format( 'checks.setHours' ),
         AppStringProvider.format( 'checks.setAttractionHoursFrom' ),
         AppStringProvider.format( 'checks.extendedAttractionHoursThrough' ),
         AppStringProvider.format( 'checks.trimmedAttractionHoursThrough' ),
         AppStringProvider.format( 'checks.setViewingAlert' ),
         AppStringProvider.format( 'checks.updatedHours' ),
         AppStringProvider.format( 'checks.updatedViewingAlert' ),
         AppStringProvider.format( 'checks.extendedViewingAlertThrough' ),
         AppStringProvider.format( 'checks.extendedViewingHoursThrough' ),
         AppStringProvider.format( 'checks.trimmedClosedForSeasonThrough' ),
         AppStringProvider.format( 'checks.trimmedOpenForSeasonThrough' ),
         AppStringProvider.format( 'checks.trimmedScheduleThrough' ),
         AppStringProvider.format( 'checks.trimmedViewingHoursThrough' ),
         AppStringProvider.format( 'checks.trimmedUpdateThrough' ),
         AppStringProvider.format( 'checks.setViewingHoursFrom' ),
         AppStringProvider.format( 'checks.removedViewingHours' ),
      )

      if category.items == []:
         return False

      return all(
         any( phrase in detail for phrase in phrases for detail in item.details )
         for item in category.items
      )


   @classmethod
   def category_is_fixed( cls, category: Category ) -> bool:
      return cls.fixed_category( category.title ) or cls.recorded_fix( category )


   @classmethod
   def category_block( cls, category: Category ) -> str:
      if category.count == 0:
         return ''

      number_color = ColorTokens.color( ColorToken.BRAND_PRIMARY )
      title_color = ColorTokens.color( ColorToken.BRAND_PRIMARY_DARK )

      if category.count > 0 and cls.category_is_fixed( category ):
         title_color = ColorTokens.color( ColorToken.BRAND_PRIMARY )
      elif category.count > 0:
         number_color = ColorTokens.color( ColorToken.DANGER )
         title_color = ColorTokens.color( ColorToken.DANGER )

      title_cell = cls.markup(
         'category_title',
         title=cls.text( category.title ),
         title_color=title_color,
      )
      count_badge = cls.markup(
         'category_count',
         number_color=number_color,
         count=cls.text( str( category.count ) ),
      )
      rows = [ cls.markup( 'row', cells=title_cell + count_badge ) ]
      rows.extend(
         cls.rows_for( category.title, item )
         for item in category.items
      )
      return ''.join( rows )


   @classmethod
   def section_card( cls, section: Section ) -> str:
      title = cls.markup(
         'section_title',
         title=cls.text( section.kind ),
      )
      rows = [ cls.markup( 'row', cells=title ) ]

      if section.categories:
         rows.append(
            cls.markup(
               'section_categories',
               categories=''.join(
                  cls.category_block( category )
                  for category in section.categories
               ),
            )
         )

      return cls.markup( 'section_card', rows=''.join( rows ) )


   @classmethod
   def merged_categories( cls, categories: list[ Category ] ) -> list[ Category ]:
      merged: list[ Category ] = []
      by_title: dict[ str, Category ] = {}

      for category in categories:
         current = by_title.get( category.title )

         if current is None:
            current = Category( category.title, category.count, list( category.items ) )
            by_title[ category.title ] = current
            merged.append( current )
            continue

         current.count += category.count
         current.items.extend( category.items )

      return merged


   @classmethod
   def has_issue( cls, categories: list[ Category ] ) -> bool:
      return any( category.count > 0 for category in categories )


   @classmethod
   def cards( cls, report: Report ) -> list[ Section ]:
      built = []

      for label in CheckReportParser.count_labels():
         kinds = cls.count_kinds().get( label, [] )
         sources = [
            section
            for section in report.sections
            if section.kind in kinds
         ]
         categories = cls.merged_categories( [
            category
            for section in sources
            for category in section.categories
         ] )

         if sources == [] or not cls.has_issue( categories ):
            continue

         built.append( Section( label, sources[ 0 ].day, '', categories ) )

      return built


   @classmethod
   def render_html(
         cls,
         body: str,
         exit_code: int,
         fixes_not_merged: bool = False ) -> str:
      report = CheckReportParser.parse_report( body )
      day = report.sections[ 0 ].day
      status = cls.status_copy(
         exit_code,
         report.error_count,
         report.fixed_count,
         fixes_not_merged,
      )
      date_line = cls.markup( 'date_line', day=cls.text( DateValues.format_display_weekday( day ) ) )
      sections = cls.cards( report )
      content = (
         cls.markup( 'header', title_padding='6px 24px 2px', date_line=date_line )
         + cls.markup(
            'status',
            headline_color=status.headline_color,
            headline=cls.text( status.headline ),
            summary=cls.text( status.summary ),
         )
         + cls.count_grid( report )
         + ''.join( cls.section_card( section ) for section in sections )
      )
      return cls.markup( 'document', content=content )
