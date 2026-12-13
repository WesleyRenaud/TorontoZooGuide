from __future__ import annotations

from datetime import date
from email.message import EmailMessage
from pathlib import Path
import sys
import textwrap
from typing import NamedTuple

import pytest

from api.app_string_provider import AppStringProvider
from tools.checks.animal_detail_image import AnimalDetailImage
from tools.checks.attraction_detail_image import AttractionDetailImage
from tools.checks.check_email_renderer import CheckEmailRenderer
from tools.checks.check_report import CheckReport
from tools.checks.check_report_parser import CheckReportParser
from tools.checks.color_token import ColorToken
from tools.checks.color_tokens import ColorTokens
from tools.checks.count import Count
from tools.checks.exhibit_region_colors import ExhibitRegionColors
from tools.checks.paths import Paths
from tools.fix.send_summary import SendSummary as send_summary
import tools.fix.send_summary as send_summary_module


class CheckRun( NamedTuple ):
   body: str
   exit_code: int


class SmtpLogin( NamedTuple ):
   username: str
   password: str


class FakeSmtp():
   instances: list[ FakeSmtp ] = []
   host: str
   port: int
   timeout: int
   started_tls: bool
   logged_in: SmtpLogin | None
   sent: EmailMessage | None
   quit_called: bool


   def __init__( self, host: str, port: int, timeout: int ) -> None:
      self.host = host
      self.port = port
      self.timeout = timeout
      self.started_tls = False
      self.logged_in = None
      self.sent = None
      self.quit_called = False
      FakeSmtp.instances.append( self )


   def ehlo( self ) -> None:
      return None


   def starttls( self ) -> None:
      self.started_tls = True


   def login( self, username: str, password: str ) -> None:
      self.logged_in = SmtpLogin( username, password )


   def send_message( self, message: EmailMessage ) -> None:
      self.sent = message


   def quit( self ) -> None:
      self.quit_called = True


class FailingSmtp( FakeSmtp ):
   def login( self, username: str, password: str ) -> None:
      raise OSError( 'login failed' )


def _output_file( path: Path, body: str ) -> Path:
   output = path / 'check-output.txt'
   output.write_text( body )
   return output


def _run_main(
      monkeypatch: pytest.MonkeyPatch,
      output: Path,
      exit_code: int,
      password: str | None ) -> int:
   if password is None:
      monkeypatch.delenv( send_summary.PASSWORD_VARIABLE, raising=False )
   else:
      monkeypatch.setenv( send_summary.PASSWORD_VARIABLE, password )

   monkeypatch.setattr(
      sys,
      'argv',
      [
         'fix',
         '--output',
         str( output ),
         '--exit-code',
         str( exit_code ),
      ],
   )
   return send_summary.main()


CLEAR_REPORT = f"""Wild encounter schedule check for 2026-11-04. Booking dates compared from 2026-11-05 through 2027-12-09.

{ CheckReport.category_line( 'checks.scheduledInAppOnly', 0 ) }

{ CheckReport.category_line( 'checks.scheduledOnWebsiteOnly', 0 ) }

Seasonal off-display check for 2026-11-04. The seasonal curves are not ramping down, so off-display flags were not compared.
Zoo Hours check for 2026-11-04.

{ CheckReport.category_line( 'checks.websiteOnly', 1 ) }
  2027-01-01 to 2027-03-12 (71 days): open 09:30, last admission 15:30, close 16:30
    Website: daily

{ CheckReport.category_line( 'checks.appOnly', 0 ) }

""" + CheckReportParser.format_counts( zoo_hours=1 ) + """

""" + CheckReportParser.format_error_count( 1 ) + """
"""


def unreachable_body() -> str:
   return AppStringProvider.format(
      'checks.couldNotReachWebsite',
      url='https://www.torontozoo.com/alerts',
   ) + '\n'


def Test_ParseReport_TestSample_ExpectSectionsAndCounts() -> None:
   report = CheckReportParser.parse_report( CLEAR_REPORT )

   assert report.error_count == 1
   assert report.counts[ 0 ] == Count( label='Zoo Hours', count=1 )
   assert report.counts[ 1 ] == Count( label='Animals', count=0 )
   assert report.counts[ 2 ] == Count( label='Closure Updates', count=0 )
   assert report.counts[ 3 ] == Count( label='Exhibits', count=0 )
   assert report.counts[ 4 ] == Count( label='Attractions', count=0 )
   assert report.counts[ 5 ] == Count( label='Zoo Events', count=0 )
   assert report.counts[ 6 ] == Count( label='Wild Encounters', count=0 )
   assert report.counts[ -2 ] == Count( label='Gift Shops', count=0 )
   assert report.counts[ -1 ] == Count( label='Drinking Fountains', count=0 )
   assert report.sections[ 0 ].kind == 'Wild encounter schedule'
   assert report.sections[ 0 ].note.startswith( CheckReport.text( 'checks.bookingDatesCompared' ) )
   assert report.sections[ 1 ].note.startswith( 'The seasonal curves' )
   assert report.sections[ 2 ].categories[ 0 ].count == 1
   assert report.sections[ 2 ].categories[ 0 ].items[ 0 ].title.startswith( '2027-01-01' )
   assert report.sections[ 2 ].categories[ 0 ].items[ 0 ].details == [ 'Website: daily' ]


def Test_RenderHtml_TestAnimalCatalogAndOffDisplay_ExpectOneSection() -> None:
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalOffDisplay', date( 2026, 11, 4 ) ) }

      { CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Polar Bear', second='Africa Savanna' ) }

      { CheckReport.category_line( 'checks.offForSeasonAppOnly', 1 ) }
        Marabou Stork

      Animal list check for 2026-11-04.

      { CheckReport.category_line( 'checks.websiteOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Capybara', second='Americas Pavilion' ) }

      { CheckReport.category_line( 'checks.appOnly', 0 ) }

      { CheckReportParser.format_counts( animals=3 ) }

      { CheckReportParser.format_error_count( 2 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )

   assert html.count( '>Animals<' ) == 2
   assert 'Animal list' not in html
   assert 'Animals off display' not in html
   assert CheckReport.text( 'checks.websiteOnly' ) in html
   assert 'Capybara' in html
   assert 'Americas Pavilion' in html
   colors = ExhibitRegionColors.place_colors( 'Americas Pavilion' )
   assert colors.background in html
   assert colors.foreground in html
   assert CheckReport.text( 'checks.offForSeasonWebsiteOnly' ) in html
   assert 'Polar Bear' in html
   assert '<img ' not in html
   assert html.index( '>Animals<' ) < html.index( '>Wild Encounters<' )
   assert html.index( '>Wild Encounters<' ) < html.index( 'Polar Bear' )
   assert html.index( '>Wild Encounters<' ) < html.index( 'Marabou Stork' )
   assert html.index( '>Wild Encounters<' ) < html.index( 'Capybara' )


def Test_RenderHtml_TestClosureUpdate_ExpectOwnTab() -> None:
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'closureUpdate', date( 2026, 11, 14 ) ) }

      { CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) }
        Indo-Malaya Pavilion Construction
          Extended the update through December 14, 2026.

      { CheckReportParser.format_counts( closure_updates=1 ) }

      { CheckReportParser.format_error_count( 1 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )

   assert html.count( '>Closure Updates<' ) == 2
   assert html.count( '>Animals<' ) == 1


def Test_RenderHtml_TestChecksRunFirst_ExpectCardsFollowTabs() -> None:
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalExhibit', date( 2026, 11, 14 ) ) }

      { CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) }
        African Rainforest Pavilion

      { CheckReport.heading( 'wildEncounter', date( 2026, 11, 14 ) ) }

      { CheckReport.category_line( 'checks.scheduledOnWebsiteOnly', 1 ) }
        Giraffe

      { CheckReport.heading( 'animalList', date( 2026, 11, 14 ) ) }

      { CheckReport.category_line( 'checks.websiteCatalogueNotInApp', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Tiger', second='Africa Savanna' ) }

      { CheckReportParser.format_counts( animals=1, exhibits=1, encounters=1 ) }

      { CheckReportParser.format_error_count( 3 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )
   animals = html.index( '>Animals<', html.index( '>Animals<' ) + 1 )
   exhibits = html.index( '>Exhibits<', html.index( '>Exhibits<' ) + 1 )
   encounters = html.index( '>Wild Encounters<', html.index( '>Wild Encounters<' ) + 1 )

   assert animals < exhibits < encounters


def Test_RenderHtml_TestSplitAnimalCatalog_ExpectBothSides() -> None:
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'animalList', date( 2026, 11, 4 ) ) }

      { CheckReport.category_line( 'checks.websiteCatalogueNotInApp', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Tiger', second='Africa Savanna' ) }

      { CheckReport.heading( 'animalList', date( 2026, 11, 4 ) ) }

      { CheckReport.category_line( 'checks.appCatalogueNotOnWebsite', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Penguin', second='Africa Savanna' ) }

      { CheckReportParser.format_counts( animals=2 ) }

      { CheckReportParser.format_error_count( 2 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )

   assert html.count( '>Animals<' ) == 2
   assert 'Animal list' not in html
   assert 'Tiger' in html
   assert 'Penguin' in html
   assert html.index( 'Tiger' ) < html.index( 'Penguin' )


def Test_EmbedLocalImages_TestAppPhoto_ExpectShortContentId() -> None:
   photo = AnimalDetailImage.source( 'Africa Savanna', 'Red Panda' )
   embedded = CheckEmailRenderer.embed_local_images(
      f'<img src="{ CheckEmailRenderer.image_src( photo ) }">'
   )
   image = embedded.images[ 0 ]

   assert image.content_id.endswith( '@zoo.guide>' )
   assert 'ip6.arpa' not in image.content_id
   assert image.src() in embedded.html


def Test_RenderHtml_TestCorrectedOffDisplay_ExpectPhotoExhibitAndCorrection() -> None:
   photo = AnimalDetailImage.source( 'Kids Zoo', "Harris's Hawk" )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalOffDisplay', date( 2026, 11, 7 ) ) }

      { CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first="Harris's Hawk", second='Kids Zoo' ) }
          { CheckReport.text( 'checks.photo' ) }{ photo }
          { CheckReport.text( 'checks.setOffDisplayForSeasonFrom' ) }November 7, 2026{ CheckReport.text( 'checks.dateThrough' ) }March 31, 2027{ CheckReport.text( 'checks.period' ) }

      { CheckReport.category_line( 'checks.offForSeasonAppOnly', 0 ) }

      { CheckReportParser.format_counts( animals=1 ) }

      { CheckReportParser.format_error_count( 1 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )
   colors = ExhibitRegionColors.place_colors( 'Kids Zoo' )

   assert f'<span style="color:{ colors.foreground };">Harris&#x27;s Hawk</span>' in html
   assert 'Kids Zoo' in html
   assert colors.background in html
   assert colors.foreground in html
   image = CheckEmailRenderer.image_src( photo )
   label = f'<span style="color:{ colors.foreground };">Harris&#x27;s Hawk</span>'
   correction = CheckReport.text( 'checks.setOffDisplayForSeasonFrom' )
   assert image in html
   assert html.index( '>Wild Encounters<' ) < html.index( image )
   assert html.index( image ) < html.index( label ) < html.index( correction )
   assert '</tr>' in html[ html.index( image ):html.index( label ) ]
   assert f'border:3px solid { colors.foreground }' in html
   assert 'white-space:nowrap' in html
   assert (
      CheckReport.text( 'checks.setOffDisplayForSeasonFrom' )
      + 'November 7, 2026'
      + CheckReport.text( 'checks.dateThrough' )
      + 'March 31, 2027'
      + CheckReport.text( 'checks.period' )
   ) in html
   assert CheckReport.text( 'checks.photo' ) not in html


def Test_RenderHtml_TestCorrectedAppOffDisplay_ExpectPhotoExhibitAndCorrection() -> None:
   photo = AnimalDetailImage.source( 'Kids Zoo', 'Abyssinian Ground Hornbill' )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalOffDisplay', date( 2027, 3, 15 ) ) }

      { CheckReport.category_line( 'checks.offForSeasonAppOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Abyssinian Ground Hornbill', second='Kids Zoo' ) }
          { CheckReport.text( 'checks.photo' ) }{ photo }
          { CheckReport.text( 'checks.setOnDisplayForSeason' ) }

      { CheckReportParser.format_counts( animals=1 ) }

      { CheckReportParser.format_error_count( 1 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )
   colors = ExhibitRegionColors.place_colors( 'Kids Zoo' )
   image = CheckEmailRenderer.image_src( photo )
   label = f'<span style="color:{ colors.foreground };">Abyssinian Ground Hornbill</span>'

   assert image in html
   assert label in html
   assert html.index( image ) < html.index( label )
   assert CheckReport.text( 'checks.setOnDisplayForSeason' ) in html
   assert CheckReport.text( 'checks.photo' ) not in html
   assert f'border:3px solid { colors.foreground }' in html


def Test_RenderHtml_TestAttractionChecks_ExpectSecondTabAndOneSection() -> None:
   closed = CheckReport.text( 'checks.closedForSeasonWebsiteOnly' )
   website_only = CheckReport.text( 'checks.websiteOnly' )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalAttraction', date( 2026, 11, 8 ) ) }

      { CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Splash Island', second='Discovery Zone' ) }
          { CheckReport.text( 'checks.photo' ) }{ AttractionDetailImage.source( 'Splash Island' ) }
          { CheckReport.text( 'checks.setClosedForSeasonFrom' ) }November 8, 2026 through April 30, 2027.

      { CheckReport.heading( 'attractionList', date( 2026, 11, 8 ) ) }

      { CheckReport.category_line( 'checks.websiteOnly', 1 ) }
        Stingray Bay

      { CheckReport.category_line( 'checks.appOnly', 0 ) }

      { CheckReportParser.format_fixed_count( 1 ) }

      { CheckReportParser.format_counts( attractions=0, attraction_list=1 ) }

      { CheckReportParser.format_error_count( 1 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )
   green = ColorTokens.color( ColorToken.BRAND_PRIMARY )
   danger = ColorTokens.color( ColorToken.DANGER )
   attractions = html[ html.index( '>Attractions<' ):html.index( '>Wild Encounters<' ) ]

   assert html.index( '>Animals<' ) < html.index( '>Attractions<' )
   assert html.index( '>Attractions<' ) < html.index( '>Wild Encounters<' )
   assert html.count( '>Attractions<' ) == 2
   assert 'Attractions closed for the season' not in html
   assert 'Attraction list' not in html
   assert '>2<' in attractions
   assert f'color:{ danger }' in attractions
   assert f'color:{ green };">{ closed }' in html
   assert f'color:{ danger };">{ website_only }' in html
   photo = AttractionDetailImage.source( 'Splash Island' )
   image = CheckEmailRenderer.image_src( photo )
   colors = ExhibitRegionColors.region_colors( 'Discovery Zone' )

   assert image in html
   assert f'color:{ colors.foreground };">Splash Island' in html
   assert f'border:3px solid { colors.foreground }' in html
   assert html.index( image ) < html.index( 'Splash Island' )
   assert CheckReport.text( 'checks.photo' ) not in html
   assert html.index( '>Attractions<' ) < html.index( 'Splash Island' )
   assert html.index( 'Splash Island' ) < html.index( 'Stingray Bay' )


def Test_RenderHtml_TestRestaurantAndGiftShopChecks_ExpectOneSectionEach() -> None:
   closed = CheckReport.text( 'checks.closedForSeasonWebsiteOnly' )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalRestaurant', date( 2026, 11, 9 ) ) }

      { CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) }
        Cocoa Flow
          { CheckReport.text( 'checks.setClosedForSeasonFrom' ) }November 9, 2026 through February 28, 2027.

      { CheckReport.heading( 'seasonalRestaurant', date( 2026, 11, 9 ) ) }

      { CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) }
        Snack Hut

      { CheckReport.heading( 'restaurantList', date( 2026, 11, 9 ) ) }

      { CheckReport.category_line( 'checks.websiteOnly', 1 ) }
        Grill

      { CheckReport.heading( 'seasonalGiftShop', date( 2026, 11, 9 ) ) }

      { CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) }
        Eurasia Wilds Outpost

      { CheckReport.heading( 'giftShopList', date( 2026, 11, 9 ) ) }

      { CheckReport.category_line( 'checks.appOnly', 1 ) }
        Twiga Market

      { CheckReportParser.format_fixed_count( 1 ) }

      { CheckReportParser.format_counts( restaurants=2, gift_shops=2 ) }

      { CheckReportParser.format_error_count( 4 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )
   restaurant_title = html.index( '>Restaurants<', html.index( '>Restaurants<' ) + 1 )
   gift_shop_title = html.index( '>Gift Shops<', html.index( '>Gift Shops<' ) + 1 )
   restaurants = html[ restaurant_title:gift_shop_title ]
   gift_shops = html[ gift_shop_title: ]

   assert html.count( '>Restaurants<' ) == 2
   assert html.count( '>Gift Shops<' ) == 2
   assert 'Restaurants closed for the season' not in html
   assert 'Restaurant list' not in html
   assert 'Gift shops closed for the season' not in html
   assert 'Gift shop list' not in html
   assert html.count( f'>{ closed }<' ) == 2
   assert 'Cocoa Flow' in restaurants
   assert 'Snack Hut' in restaurants
   assert 'Grill' in restaurants
   assert 'Eurasia Wilds Outpost' in gift_shops
   assert 'Twiga Market' in gift_shops
   assert restaurants.index( 'Cocoa Flow' ) < restaurants.index( 'Snack Hut' )
   assert restaurants.index( 'Snack Hut' ) < restaurants.index( 'Grill' )


def Test_RenderHtml_TestRepeatedScheduleHeadings_ExpectOneCardEach() -> None:
   day = date( 2026, 11, 8 )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'wildEncounter', day ) } Compared.

      { CheckReport.category_line( 'checks.scheduledInAppOnly', 1 ) }
        Giraffe

      { CheckReport.heading( 'wildEncounter', day ) } Compared.

      { CheckReport.category_line( 'checks.scheduledOnWebsiteOnly', 1 ) }
        Kangaroo

      { CheckReport.heading( 'guardiansTalk', day ) } Compared.

      { CheckReport.category_line( 'checks.scheduledInAppOnly', 1 ) }
        Snow Leopard

      { CheckReport.heading( 'guardiansTalk', day ) } Compared.

      { CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) }
        Penguin

      { CheckReportParser.format_fixed_count( 0 ) }

      { CheckReportParser.format_counts( encounters=2, talks=2 ) }

      { CheckReportParser.format_error_count( 4 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )

   assert html.count( '>Wild Encounters<' ) == 2
   assert html.count( '>Guardians Talks<' ) == 2
   assert html.index( 'Giraffe' ) < html.index( 'Kangaroo' )
   assert html.index( 'Kangaroo' ) < html.index( 'Snow Leopard' )
   assert html.index( 'Snow Leopard' ) < html.index( 'Penguin' )


def Test_RenderHtml_TestAllAnimalErrorsFixed_ExpectGreenTotal() -> None:
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'temporaryOffDisplay', date( 2026, 11, 8 ) ) }

      { CheckReport.category_line( 'checks.temporaryOffDisplayWebsiteOnly', 2 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Brush-Tailed Bettong', second='Australasia Pavilion' ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Red-Tailed Black Cockatoo', second='Australasia Pavilion' ) }

      { CheckReportParser.format_fixed_count( 2 ) }

      { CheckReportParser.format_counts() }

      { CheckReportParser.format_error_count( 0 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 0 )
   green = ColorTokens.color( ColorToken.BRAND_PRIMARY )
   danger = ColorTokens.color( ColorToken.DANGER )
   animals = html[ html.index( '>Animals<' ):html.index( '>Closure Updates<' ) ]
   detected = CheckReportParser.format_detected( 2, 2 )

   assert detected in html
   assert f'color:{ green };">{ detected }' in html
   assert '>2<' in animals
   assert f'color:{ green }' in animals
   assert danger not in animals
   assert CheckReportParser.subject_for( body, 0 ) == (
      AppStringProvider.format( 'checks.subject.summary' )
      + CheckReportParser.format_error_count( 2 )
   )


def Test_RenderHtml_TestViewingAlertFixed_ExpectGreenCountAndPhoto() -> None:
   photo = AnimalDetailImage.source( 'Tundra Trek', 'Polar Bear' )
   title = CheckReport.text( 'checks.animalAlerts' )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'closureViewingAlert', date( 2026, 11, 13 ) ) }

      { CheckReport.category_line( 'checks.animalAlerts', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Polar Bear', second='Tundra Trek' ) }
          { CheckReport.text( 'checks.photo' ) }{ photo }
          { CheckReport.text( 'checks.setViewingAlert' ) }
          The polar bear underwater viewing area at Tundra Trek is closed for maintenance.

      { CheckReportParser.format_fixed_count( 1 ) }

      { CheckReportParser.format_counts() }

      { CheckReportParser.format_error_count( 0 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 0 )
   green = ColorTokens.color( ColorToken.BRAND_PRIMARY )
   danger = ColorTokens.color( ColorToken.DANGER )
   animals = html[ html.index( '>Animals<' ):html.index( '>Closure Updates<' ) ]

   assert f'color:{ green };">{ title }' in html
   assert danger not in animals
   assert CheckEmailRenderer.image_src( photo ) in html
   assert CheckReport.text( 'checks.photo' ) not in html


def Test_RenderHtml_TestViewingAlertRemoved_ExpectGreenCount() -> None:
   title = CheckReport.text( 'checks.appOnly' )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'closureViewingAlert', date( 2026, 11, 13 ) ) }

      { CheckReport.category_line( 'checks.animalAlerts', 0 ) }

      { CheckReport.category_line( 'checks.appOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Snow Leopard', second='Eurasia Wilds' ) }
          { CheckReport.text( 'checks.removedViewingAlert' ) }
          Pemba is moving to a new zoo.

      { CheckReportParser.format_fixed_count( 1 ) }

      { CheckReportParser.format_counts() }

      { CheckReportParser.format_error_count( 0 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 0 )
   green = ColorTokens.color( ColorToken.BRAND_PRIMARY )
   danger = ColorTokens.color( ColorToken.DANGER )
   animals = html[ html.index( '>Animals<' ):html.index( '>Closure Updates<' ) ]

   assert f'color:{ green };">{ title }' in html
   assert 'Pemba is moving to a new zoo.' in html
   assert danger not in animals


def Test_RenderHtml_TestOneErrorFixed_ExpectFixedHeadline() -> None:
   fixed = CheckReportParser.format_fixed_count( 1 )
   body = textwrap.dedent(
      f"""\
      Zoo Hours check for 2026-11-04.

      { CheckReport.category_line( 'checks.websiteOnly', 2 ) }

      { CheckReport.category_line( 'checks.appOnly', 0 ) }

      { fixed }

      { CheckReportParser.format_counts( zoo_hours=2 ) }

      { CheckReportParser.format_error_count( 2 ) }
      """
   )
   report = CheckReportParser.parse_report( body )
   html = CheckEmailRenderer.render_html( body, 1 )

   detected = CheckReportParser.format_detected( 3, 1 )

   assert report.fixed_count == 1
   assert report.error_count == 2
   assert detected in html
   assert fixed not in html
   assert CheckReport.text( 'checks.status.differ' ) in html
   danger = ColorTokens.color( ColorToken.DANGER )
   assert f'color:{ danger };">{ detected }' in html


def Test_RenderHtml_TestFixedAndCatalogueMiss_ExpectGreenFixAndDangerMiss() -> None:
   fixed_title = CheckReport.text( 'checks.offForSeasonAppOnly' )
   missed_title = CheckReport.text( 'checks.websiteCatalogueNotInApp' )
   photo = AnimalDetailImage.source( 'Africa Savanna', 'Tiger' )
   body = textwrap.dedent(
      f"""\
      Seasonal off-display check for 2026-11-04.

      { CheckReport.category_line( 'checks.offForSeasonAppOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Warthog', second='Africa Savanna' ) }

      Animal list check for 2026-11-04.

      { CheckReport.category_line( 'checks.websiteCatalogueNotInApp', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Tiger', second='Africa Savanna' ) }
          { CheckReport.text( 'checks.photo' ) }{ photo }

      { CheckReport.category_line( 'checks.appOnly', 0 ) }

      { CheckReportParser.format_fixed_count( 1 ) }

      { CheckReportParser.format_counts( animals=1 ) }

      { CheckReportParser.format_error_count( 1 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )
   green = ColorTokens.color( ColorToken.BRAND_PRIMARY )
   danger = ColorTokens.color( ColorToken.DANGER )
   detected = CheckReportParser.format_detected( 2, 1 )

   assert f'color:{ danger };">{ detected }' in html
   animals = html[ html.index( '>Animals<' ):html.index( '>Closure Updates<' ) ]
   assert '>2<' in animals
   assert f'color:{ danger }' in animals
   assert html.index( '>Wild Encounters<' ) < html.index( 'Warthog' )
   assert f'color:{ green };">{ fixed_title }' in html
   assert f'color:{ danger };">{ missed_title }' in html
   assert CheckReport.text( 'checks.appOnly' ) not in html
   colors = ExhibitRegionColors.place_colors( 'Africa Savanna' )
   assert f'color:{ colors.foreground };">Tiger' in html
   image = CheckEmailRenderer.image_src( photo )
   assert image in html
   assert html.index( image ) < html.index( '>Tiger<' )


def Test_RenderHtml_TestIssues_ExpectStyledDetails() -> None:
   html = CheckEmailRenderer.render_html( CLEAR_REPORT, 1 )

   assert CheckReport.text( 'checks.status.allClear' ) not in html
   assert CheckReport.text( 'checks.appOnly' ) not in html
   assert CheckReportParser.format_detected( 1, 0 ) in html
   assert CheckReportParser.format_fixed_count( 0 ) not in html
   assert 'Wednesday, November 4, 2026' in html
   assert 'Zoo Hours' in html
   assert '2027-01-01 to 2027-03-12' in html
   assert 'The seasonal curves are not ramping down' not in html
   assert CheckReport.text( 'checks.bookingDatesCompared' ) not in html
   assert ColorTokens.color( ColorToken.BRAND_PRIMARY ) in html
   assert ColorTokens.color( ColorToken.DANGER ) in html


def Test_RenderHtml_TestClear_ExpectAllClear() -> None:
   body = textwrap.dedent(
      f"""\
      Zoo Hours check for 2026-11-04.

      { CheckReport.category_line( 'checks.websiteOnly', 0 ) }

      { CheckReport.category_line( 'checks.appOnly', 0 ) }

      { CheckReportParser.format_counts() }

      { CheckReportParser.format_error_count( 0 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 0 )

   assert CheckReport.text( 'checks.status.noneDetected' ) in html
   assert CheckReportParser.format_fixed_count( 0 ) not in html
   assert CheckReport.text( 'checks.status.websiteMatches' ) in html
   assert 'height:64px' in html[ html.index( 'Animals' ) - 240:html.index( 'Animals' ) ]
   assert 'height:64px' in html[ html.index( 'Guardians Talks' ) - 240:html.index( 'Guardians Talks' ) ]
   assert '2027-01-01' not in html


def Test_RenderHtml_TestFailure_ExpectCrash() -> None:
   with pytest.raises( RuntimeError ):
      CheckEmailRenderer.render_html(
         'Zoo Hours check for 2026-11-04.\n\n'
         + CheckReportParser.format_error_count( 0 )
         + '\n',
         2,
      )


def Test_SubjectFor_TestZeroErrors_ExpectSummarySubject() -> None:
   subject = CheckReportParser.subject_for(
      'detail\n\n' + CheckReportParser.format_error_count( 0 ) + '\n',
      0,
   )

   assert subject == (
      AppStringProvider.format( 'checks.subject.summary' )
      + CheckReportParser.format_error_count( 0 )
   )


def Test_SubjectFor_TestOneError_ExpectSummarySubject() -> None:
   subject = CheckReportParser.subject_for(
      'detail\n\n' + CheckReportParser.format_error_count( 1 ) + '\n',
      1,
   )

   assert subject == (
      AppStringProvider.format( 'checks.subject.summary' )
      + CheckReportParser.format_error_count( 1 )
   )


def Test_SubjectFor_TestFixedErrors_ExpectAllErrors() -> None:
   body = (
      CheckReportParser.format_fixed_count( 2 )
      + '\n\n'
      + CheckReportParser.format_error_count( 0 )
      + '\n'
   )

   subject = CheckReportParser.subject_for( body, 0 )

   assert subject == (
      AppStringProvider.format( 'checks.subject.summary' )
      + CheckReportParser.format_error_count( 2 )
   )


def Test_SubjectFor_TestFailedCheck_ExpectCrash() -> None:
   with pytest.raises( RuntimeError, match='Could not fetch the page.' ):
      CheckReportParser.subject_for( 'Could not fetch the page.', 2 )


def Test_SendSummary_TestMessage_ExpectLoginAndSend(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )

   send_summary.send_summary(
      'Zoo Hours check for 2026-11-04.\n\n'
      + CheckReportParser.format_error_count( 2 )
      + '\n',
      1,
      'app-password',
   )

   server = FakeSmtp.instances[ 0 ]
   message = server.sent
   assert server.host == send_summary.SMTP_HOST
   assert server.port == send_summary.SMTP_PORT
   assert server.timeout == 30
   assert server.started_tls
   assert server.logged_in == SmtpLogin(
      send_summary.EMAIL_ADDRESS,
      'app-password' )
   assert server.quit_called
   assert message is not None
   assert message[ 'Subject' ] == (
      AppStringProvider.format( 'checks.subject.summary' )
      + CheckReportParser.format_error_count( 2 )
   )
   assert message[ 'From' ] == send_summary.EMAIL_ADDRESS
   assert message[ 'To' ] == send_summary.EMAIL_ADDRESS
   html = message.get_body( preferencelist=( 'html', ) ).get_content()
   assert CheckReportParser.format_error_count( 2 ) in html
   assert CheckReportParser.format_fixed_count( 0 ) not in html
   assert ColorTokens.color( ColorToken.BRAND_PRIMARY ) in html
   assert 'Toronto Zoo Guide' in html


def Test_SendSummary_TestAppPhoto_ExpectRelatedImage(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   photo = AnimalDetailImage.source( 'Africa Savanna', 'Warthog' )
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )

   send_summary.send_summary(
      CheckReport.heading( 'seasonalOffDisplay', date( 2026, 11, 7 ) ) + '\n\n'
      + CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 1 )
      + '\n  '
      + AppStringProvider.format( 'format.middleDotPair', first='Warthog', second='Africa Savanna' )
      + '\n    '
      + CheckReport.text( 'checks.photo' )
      + photo
      + '\n\n'
      + CheckReportParser.format_error_count( 1 )
      + '\n',
      1,
      'app-password',
   )

   message = FakeSmtp.instances[ 0 ].sent
   html = message.get_body( preferencelist=( 'html', ) ).get_content()
   images = [
      part
      for part in message.walk()
      if part.get_content_maintype() == 'image'
   ]

   assert photo != ''
   assert 'cid:' in html
   assert 'file:' not in html
   content = images[ 0 ].get_content()
   assert images[ 0 ].get_content_subtype() == 'jpeg'
   assert content.startswith( b'\xff\xd8' )
   assert len( content ) < ( Paths.ROOT / photo ).stat().st_size


def Test_Main_TestMissingPassword_ExpectExitCode2(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   output = _output_file( tmp_path, CheckReportParser.format_error_count( 0 ) + '\n' )

   result = _run_main( monkeypatch, output, 0, None )

   captured = capsys.readouterr()
   assert result == 2
   assert send_summary.PASSWORD_VARIABLE in captured.err


def Test_Main_TestMissingOutput_ExpectExitCode2(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   result = _run_main( monkeypatch, tmp_path / 'missing.txt', 0, 'app-password' )

   captured = capsys.readouterr()
   assert result == 2
   assert 'Could not find' in captured.err


def Test_Main_TestSmtpFailure_ExpectExitCode2(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   output = _output_file(
      tmp_path,
      'Zoo Hours check for 2026-11-04.\n\n'
      + CheckReportParser.format_error_count( 0 )
      + '\n',
   )
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FailingSmtp )

   result = _run_main( monkeypatch, output, 0, 'app-password' )

   captured = capsys.readouterr()
   assert result == 2
   assert 'login failed' in captured.err


def Test_Main_TestPreview_ExpectOpenedHtml(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   html_path = tmp_path / 'email.html'
   opened: list[ Path ] = []
   monkeypatch.setattr(
      send_summary,
      'run_check',
      lambda: CheckRun(
         'Zoo Hours check for 2026-11-04.\n\n'
         + CheckReportParser.format_fixed_count( 0 )
         + '\n\n'
         + CheckReportParser.format_error_count( 0 )
         + '\n',
         0,
      ),
   )
   monkeypatch.setattr(
      send_summary,
      'open_preview',
      lambda path: opened.append( path ),
   )
   monkeypatch.setattr(
      sys,
      'argv',
      [ 'fix', '--preview', '--html', str( html_path ) ],
   )

   result = send_summary.main()

   captured = capsys.readouterr()
   assert result == 0
   assert opened == [ html_path ]
   assert CheckReport.text( 'checks.status.noneDetected' ) in html_path.read_text()
   assert str( html_path ) in captured.out


def Test_Main_TestSentSummary_ExpectExitCode0(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   output = _output_file(
      tmp_path,
      'Zoo Hours check for 2026-11-04.\n\ndetail\n\n'
      + CheckReportParser.format_error_count( 0 )
      + '\n',
   )
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )

   result = _run_main( monkeypatch, output, 0, 'app-password' )

   assert result == 0
   assert FakeSmtp.instances[ 0 ].sent is not None


def Test_SummaryLine_TestCheckStopped_ExpectCrash() -> None:
   body = 'Could not write the viewing alert.\n'

   with pytest.raises( RuntimeError, match='Could not write the viewing alert.' ):
      send_summary.summary_line( body )


def Test_Main_TestCheckCrashed_ExpectCrash(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )
   monkeypatch.setenv( send_summary.PASSWORD_VARIABLE, 'app-password' )
   monkeypatch.setattr( send_summary, 'run_check', lambda: CheckRun( 'ValueError: boom\n', 1 ) )
   monkeypatch.setattr( sys, 'argv', [ 'fix' ] )

   with pytest.raises( RuntimeError, match='ValueError: boom' ):
      send_summary.main()

   assert FakeSmtp.instances == []


def Test_SummaryLine_TestNothingFixed_ExpectNoErrorsDetected() -> None:
   body = (
      CheckReportParser.format_fixed_count( 0 )
      + '\n\n'
      + CheckReportParser.format_error_count( 0 )
      + '\n'
   )

   assert send_summary.summary_line( body ) == CheckReport.text( 'checks.status.noneDetected' )


def Test_SummaryLine_TestNothingFixedWithErrors_ExpectErrorCount() -> None:
   body = (
      CheckReportParser.format_fixed_count( 0 )
      + '\n\n'
      + CheckReportParser.format_error_count( 2 )
      + '\n'
   )

   assert send_summary.summary_line( body ) == CheckReportParser.format_detected( 2, 0 )


def Test_Main_TestNoArgs_ExpectCheckEmailed(
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   summary = CheckReportParser.format_detected( 2, 1 )
   report = (
      'Zoo Hours check for 2026-11-04.\n\n'
      + CheckReportParser.format_fixed_count( 1 )
      + '\n\n'
      + CheckReportParser.format_error_count( 1 )
      + '\n'
   )
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )
   monkeypatch.setenv( send_summary.PASSWORD_VARIABLE, 'app-password' )
   monkeypatch.setattr( send_summary, 'run_check', lambda: CheckRun( report, 1 ) )
   monkeypatch.setattr( sys, 'argv', [ 'fix' ] )

   result = send_summary.main()

   captured = capsys.readouterr()
   assert result == 1
   assert captured.out == summary + '\n'
   assert 'Zoo Hours' not in captured.out
   assert report not in captured.err
   assert FakeSmtp.instances[ 0 ].sent is not None


def Test_Main_TestNoArgsMissingPassword_ExpectExitCode2(
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   def run_check() -> CheckRun:
      raise AssertionError( 'run_check' )

   monkeypatch.delenv( send_summary.PASSWORD_VARIABLE, raising=False )
   monkeypatch.setattr( sys, 'argv', [ 'fix' ] )
   monkeypatch.setattr( send_summary, 'run_check', run_check )

   result = send_summary.main()

   captured = capsys.readouterr()
   assert result == 2
   assert send_summary.PASSWORD_VARIABLE in captured.err


def Test_RenderHtml_TestAmenityWindowChecks_ExpectFoldedSections() -> None:
   day = date( 2026, 11, 9 )
   windows = CheckReport.text( 'checks.windowsDoNotAlign' )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalAttraction', day ) }

      { CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) }
        Splash Island

      { CheckReport.heading( 'attractionWindow', day ) } Compared.

      { CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) }
        Zoomobile

      { CheckReport.heading( 'seasonalRestaurant', day ) }

      { CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) }
        Cocoa Flow

      { CheckReport.heading( 'restaurantWindow', day ) } Compared.

      { CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) }
        Peacock Café

      { CheckReport.heading( 'seasonalGiftShop', day ) }

      { CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) }
        Savanna Shop

      { CheckReport.heading( 'giftShopWindow', day ) } Compared.

      { CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) }
        Zootique

      { CheckReportParser.format_counts(
         attractions=1,
         restaurants=1,
         gift_shops=1,
      ) }

      { CheckReportParser.format_error_count( 3 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )

   assert html.count( '>Attractions<' ) == 2
   assert html.count( '>Restaurants<' ) == 2
   assert html.count( '>Gift Shops<' ) == 2
   assert 'Attractions closed for the season' not in html
   assert 'Restaurants closed for the season' not in html
   assert 'Gift shops closed for the season' not in html
   assert html.count( f'>{ windows }<' ) == 3


def Test_Main_TestWebsiteUnreachable_ExpectMessageAndExitCode2WithoutEmail(
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )
   monkeypatch.setenv( send_summary.PASSWORD_VARIABLE, 'app-password' )
   monkeypatch.setattr( send_summary, 'run_check', lambda: CheckRun( unreachable_body(), 2 ) )
   monkeypatch.setattr( sys, 'argv', [ 'fix' ] )

   result = send_summary.main()

   captured = capsys.readouterr()
   assert result == 2
   assert captured.err == unreachable_body()
   assert captured.out == ''
   assert FakeSmtp.instances == []


def Test_Main_TestPreviewWebsiteUnreachable_ExpectMessageAndExitCode2(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   html_path = tmp_path / 'email.html'
   opened: list[ Path ] = []
   monkeypatch.setattr( send_summary, 'run_check', lambda: CheckRun( unreachable_body(), 2 ) )
   monkeypatch.setattr( send_summary, 'open_preview', lambda path: opened.append( path ) )
   monkeypatch.setattr( sys, 'argv', [ 'fix', '--preview', '--html', str( html_path ) ] )

   result = send_summary.main()

   captured = capsys.readouterr()
   assert result == 2
   assert captured.err == unreachable_body()
   assert opened == []
   assert not html_path.exists()
