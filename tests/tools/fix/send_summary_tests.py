from __future__ import annotations

from datetime import date
from datetime import time
from email.message import EmailMessage
from pathlib import Path
import sys
import textwrap
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.app_string_provider import AppStringProvider
from api.shared.date_values import DateValues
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

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AMERICAS_PAVILION = TestPlaces.exhibits.AMERICAS_PAVILION
ANIMAL_LIST = 'Animal list'
ATTRACTIONS_CLOSED_FOR_THE_SEASON = 'Attractions closed for the season'
CLOSURE_UPDATES = '>Closure Updates<'
COCOA_FLOW = 'Cocoa Flow'
COULD_NOT_FETCH_THE_PAGE = 'Could not fetch the page.'
DATE_2027_01_01 = DateValues.date_key_string( date( 2027, 1, 1 ) )
GIFT_SHOPS = '>Gift Shops<'
GIFT_SHOPS_CLOSED_FOR_THE_SEASON = 'Gift shops closed for the season'
GUARDIANS_TALKS = 'Guardians Talks'
KIDS_ZOO = TestPlaces.exhibits.KIDS_ZOO
LOGIN_FAILED = 'login failed'
POLAR_BEAR = 'Polar Bear'
RESTAURANTS_CLOSED_FOR_THE_SEASON = 'Restaurants closed for the season'
SNACK_HUT = 'Snack Hut'
SNOW_LEOPARD = TestPlaces.animals.SNOW_LEOPARD
SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
WILD_ENCOUNTERS = '>Wild Encounters<'
ZOO_HOURS = 'Zoo Hours'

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
      raise OSError( LOGIN_FAILED )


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


CLEAR_REPORT = f"""Wild encounter schedule check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }. Booking dates compared from { DateValues.date_key_string( date( 2026, 11, 5 ) ) } through { DateValues.date_key_string( date( 2027, 12, 9 ) ) }.

{ CheckReport.category_line( 'checks.scheduledInAppOnly', 0 ) }

{ CheckReport.category_line( 'checks.scheduledOnWebsiteOnly', 0 ) }

Seasonal off display check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }. The seasonal curves are not ramping down, so off display flags were not compared.
Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.

{ CheckReport.category_line( 'checks.websiteOnly', 1 ) }
  { DateValues.date_key_string( date( 2027, 1, 1 ) ) } to { DateValues.date_key_string( date( 2027, 3, 12 ) ) } (71 days): open { DateValues.time_key_string( time( 9, 30 ) ) }, last admission { DateValues.time_key_string( time( 15, 30 ) ) }, close { DateValues.time_key_string( time( 16, 30 ) ) }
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
   assert report.counts[ 0 ] == Count( label=ZOO_HOURS, count=1 )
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
   assert report.sections[ 2 ].categories[ 0 ].items[ 0 ].title.startswith( DATE_2027_01_01 )
   assert report.sections[ 2 ].categories[ 0 ].items[ 0 ].details == [ 'Website: daily' ]


def Test_RenderHtml_TestAnimalCatalogAndOffDisplay_ExpectOneSection() -> None:
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalOffDisplay', date( 2026, 11, 4 ) ) }

      { CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Polar Bear', second='Africa Savanna' ) }

      { CheckReport.category_line( 'checks.offForSeasonAppOnly', 1 ) }
        Marabou Stork

      Animal list check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.

      { CheckReport.category_line( 'checks.websiteOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Capybara', second='Americas Pavilion' ) }

      { CheckReport.category_line( 'checks.appOnly', 0 ) }

      { CheckReportParser.format_counts( animals=3 ) }

      { CheckReportParser.format_error_count( 2 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )

   assert html.count( '>Animals<' ) == 2
   assert ANIMAL_LIST not in html
   assert 'Animals off display' not in html
   assert CheckReport.text( 'checks.websiteOnly' ) in html
   assert 'Capybara' in html
   assert AMERICAS_PAVILION in html
   colors = ExhibitRegionColors.place_colors( AMERICAS_PAVILION )
   assert colors.background in html
   assert colors.foreground in html
   assert CheckReport.text( 'checks.offForSeasonWebsiteOnly' ) in html
   assert POLAR_BEAR in html
   assert '<img ' not in html
   assert html.index( '>Animals<' ) < html.index( WILD_ENCOUNTERS )
   assert html.index( WILD_ENCOUNTERS ) < html.index( POLAR_BEAR )
   assert html.index( WILD_ENCOUNTERS ) < html.index( TestPlaces.animals.MARABOU_STORK )
   assert html.index( WILD_ENCOUNTERS ) < html.index( 'Capybara' )


def Test_RenderHtml_TestClosureUpdate_ExpectOwnTab() -> None:
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'closureUpdate', date( 2026, 11, 14 ) ) }

      { CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) }
        Indo-Malaya Pavilion Construction
          Extended the update through { DateValues.display_date_string( date( 2026, 12, 14 ) ) }.

      { CheckReportParser.format_counts( closure_updates=1 ) }

      { CheckReportParser.format_error_count( 1 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )

   assert html.count( CLOSURE_UPDATES ) == 2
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
   encounters = html.index( WILD_ENCOUNTERS, html.index( WILD_ENCOUNTERS ) + 1 )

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
   assert ANIMAL_LIST not in html
   assert 'Tiger' in html
   assert 'Penguin' in html
   assert html.index( 'Tiger' ) < html.index( 'Penguin' )


def Test_EmbedLocalImages_TestAppPhoto_ExpectShortContentId() -> None:
   photo = AnimalDetailImage.source( AFRICA_SAVANNA, TestPlaces.animals.RED_PANDA )
   embedded = CheckEmailRenderer.embed_local_images(
      f'<img src="{ CheckEmailRenderer.image_src( photo ) }">'
   )
   image = embedded.images[ 0 ]

   assert image.content_id.endswith( '@zoo.guide>' )
   assert 'ip6.arpa' not in image.content_id
   assert image.src() in embedded.html


def Test_RenderHtml_TestCorrectedOffDisplay_ExpectPhotoExhibitAndCorrection() -> None:
   photo = AnimalDetailImage.source( KIDS_ZOO, "Harris's Hawk" )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalOffDisplay', date( 2026, 11, 7 ) ) }

      { CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first="Harris's Hawk", second='Kids Zoo' ) }
          { CheckReport.text( 'checks.photo' ) }{ photo }
          { CheckReport.text( 'checks.setOffDisplayForSeasonFrom' ) }{ DateValues.display_date_string( date( 2026, 11, 7 ) ) }{ CheckReport.text( 'checks.dateThrough' ) }{ DateValues.display_date_string( date( 2027, 3, 31 ) ) }{ CheckReport.text( 'checks.period' ) }

      { CheckReport.category_line( 'checks.offForSeasonAppOnly', 0 ) }

      { CheckReportParser.format_counts( animals=1 ) }

      { CheckReportParser.format_error_count( 1 ) }
      """
   )
   html = CheckEmailRenderer.render_html( body, 1 )
   colors = ExhibitRegionColors.place_colors( KIDS_ZOO )

   assert f'<span style="color:{ colors.foreground };">Harris&#x27;s Hawk</span>' in html
   assert KIDS_ZOO in html
   assert colors.background in html
   assert colors.foreground in html
   image = CheckEmailRenderer.image_src( photo )
   label = f'<span style="color:{ colors.foreground };">Harris&#x27;s Hawk</span>'
   correction = CheckReport.text( 'checks.setOffDisplayForSeasonFrom' )
   assert image in html
   assert html.index( WILD_ENCOUNTERS ) < html.index( image )
   assert html.index( image ) < html.index( label ) < html.index( correction )
   assert '</tr>' in html[ html.index( image ):html.index( label ) ]
   assert f'border:3px solid { colors.foreground }' in html
   assert 'white-space:nowrap' in html
   assert (
      CheckReport.text( 'checks.setOffDisplayForSeasonFrom' )
      + DateValues.display_date_string( date( 2026, 11, 7 ) )
      + CheckReport.text( 'checks.dateThrough' )
      + DateValues.display_date_string( date( 2027, 3, 31 ) )
      + CheckReport.text( 'checks.period' )
   ) in html
   assert CheckReport.text( 'checks.photo' ) not in html


def Test_RenderHtml_TestCorrectedAppOffDisplay_ExpectPhotoExhibitAndCorrection() -> None:
   photo = AnimalDetailImage.source( KIDS_ZOO, 'Abyssinian Ground Hornbill' )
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
   colors = ExhibitRegionColors.place_colors( KIDS_ZOO )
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
          { CheckReport.text( 'checks.setClosedForSeasonFrom' ) }{ DateValues.display_date_string( date( 2026, 11, 8 ) ) } through { DateValues.display_date_string( date( 2027, 4, 30 ) ) }.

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
   attractions = html[ html.index( '>Attractions<' ):html.index( WILD_ENCOUNTERS ) ]

   assert html.index( '>Animals<' ) < html.index( '>Attractions<' )
   assert html.index( '>Attractions<' ) < html.index( WILD_ENCOUNTERS )
   assert html.count( '>Attractions<' ) == 2
   assert ATTRACTIONS_CLOSED_FOR_THE_SEASON not in html
   assert 'Attraction list' not in html
   assert '>2<' in attractions
   assert f'color:{ danger }' in attractions
   assert f'color:{ green };">{ closed }' in html
   assert f'color:{ danger };">{ website_only }' in html
   photo = AttractionDetailImage.source( SPLASH_ISLAND )
   image = CheckEmailRenderer.image_src( photo )
   colors = ExhibitRegionColors.region_colors( 'Discovery Zone' )

   assert image in html
   assert f'color:{ colors.foreground };">Splash Island' in html
   assert f'border:3px solid { colors.foreground }' in html
   assert html.index( image ) < html.index( SPLASH_ISLAND )
   assert CheckReport.text( 'checks.photo' ) not in html
   assert html.index( '>Attractions<' ) < html.index( SPLASH_ISLAND )
   assert html.index( SPLASH_ISLAND ) < html.index( 'Stingray Bay' )


def Test_RenderHtml_TestRestaurantAndGiftShopChecks_ExpectOneSectionEach() -> None:
   closed = CheckReport.text( 'checks.closedForSeasonWebsiteOnly' )
   body = textwrap.dedent(
      f"""\
      { CheckReport.heading( 'seasonalRestaurant', date( 2026, 11, 9 ) ) }

      { CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) }
        Cocoa Flow
          { CheckReport.text( 'checks.setClosedForSeasonFrom' ) }{ DateValues.display_date_string( date( 2026, 11, 9 ) ) } through { DateValues.display_date_string( date( 2027, 2, 28 ) ) }.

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
   gift_shop_title = html.index( GIFT_SHOPS, html.index( GIFT_SHOPS ) + 1 )
   restaurants = html[ restaurant_title:gift_shop_title ]
   gift_shops = html[ gift_shop_title: ]

   assert html.count( '>Restaurants<' ) == 2
   assert html.count( GIFT_SHOPS ) == 2
   assert RESTAURANTS_CLOSED_FOR_THE_SEASON not in html
   assert 'Restaurant list' not in html
   assert GIFT_SHOPS_CLOSED_FOR_THE_SEASON not in html
   assert 'Gift shop list' not in html
   assert html.count( f'>{ closed }<' ) == 2
   assert COCOA_FLOW in restaurants
   assert SNACK_HUT in restaurants
   assert 'Grill' in restaurants
   assert 'Eurasia Wilds Outpost' in gift_shops
   assert 'Twiga Market' in gift_shops
   assert restaurants.index( COCOA_FLOW ) < restaurants.index( SNACK_HUT )
   assert restaurants.index( SNACK_HUT ) < restaurants.index( 'Grill' )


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

   assert html.count( WILD_ENCOUNTERS ) == 2
   assert html.count( '>Guardians Talks<' ) == 2
   assert html.index( 'Giraffe' ) < html.index( 'Kangaroo' )
   assert html.index( 'Kangaroo' ) < html.index( SNOW_LEOPARD )
   assert html.index( SNOW_LEOPARD ) < html.index( 'Penguin' )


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
   animals = html[ html.index( '>Animals<' ):html.index( CLOSURE_UPDATES ) ]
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
   photo = AnimalDetailImage.source( TestPlaces.exhibits.TUNDRA_TREK, POLAR_BEAR )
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
   animals = html[ html.index( '>Animals<' ):html.index( CLOSURE_UPDATES ) ]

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
   animals = html[ html.index( '>Animals<' ):html.index( CLOSURE_UPDATES ) ]

   assert f'color:{ green };">{ title }' in html
   assert 'Pemba is moving to a new zoo.' in html
   assert danger not in animals


def Test_RenderHtml_TestOneErrorFixed_ExpectFixedHeadline() -> None:
   fixed = CheckReportParser.format_fixed_count( 1 )
   body = textwrap.dedent(
      f"""\
      Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.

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
   photo = AnimalDetailImage.source( AFRICA_SAVANNA, 'Tiger' )
   body = textwrap.dedent(
      f"""\
      Seasonal off display check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.

      { CheckReport.category_line( 'checks.offForSeasonAppOnly', 1 ) }
        { AppStringProvider.format( 'format.middleDotPair', first='Warthog', second='Africa Savanna' ) }

      Animal list check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.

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
   animals = html[ html.index( '>Animals<' ):html.index( CLOSURE_UPDATES ) ]
   assert '>2<' in animals
   assert f'color:{ danger }' in animals
   assert html.index( WILD_ENCOUNTERS ) < html.index( 'Warthog' )
   assert f'color:{ green };">{ fixed_title }' in html
   assert f'color:{ danger };">{ missed_title }' in html
   assert CheckReport.text( 'checks.appOnly' ) not in html
   colors = ExhibitRegionColors.place_colors( AFRICA_SAVANNA )
   assert f'color:{ colors.foreground };">Tiger' in html
   image = CheckEmailRenderer.image_src( photo )
   assert image in html
   assert html.index( image ) < html.index( '>Tiger<' )


def Test_RenderHtml_TestIssues_ExpectStyledDetails() -> None:
   html = CheckEmailRenderer.render_html( CLEAR_REPORT, 1 )

   assert CheckReport.text( 'checks.appOnly' ) not in html
   assert CheckReportParser.format_detected( 1, 0 ) in html
   assert CheckReportParser.format_fixed_count( 0 ) not in html
   assert DateValues.format_display_weekday( date( 2026, 11, 4 ) ) in html
   assert ZOO_HOURS in html
   assert f'{ DateValues.date_key_string( date( 2027, 1, 1 ) ) } to { DateValues.date_key_string( date( 2027, 3, 12 ) ) }' in html
   assert 'The seasonal curves are not ramping down' not in html
   assert CheckReport.text( 'checks.bookingDatesCompared' ) not in html
   assert ColorTokens.color( ColorToken.BRAND_PRIMARY ) in html
   assert ColorTokens.color( ColorToken.DANGER ) in html


def Test_RenderHtml_TestClear_ExpectAllClear() -> None:
   body = textwrap.dedent(
      f"""\
      Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.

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
   assert 'height:64px' in html[ html.index( GUARDIANS_TALKS ) - 240:html.index( GUARDIANS_TALKS ) ]
   assert DATE_2027_01_01 not in html


def Test_RenderHtml_TestFailure_ExpectCrash() -> None:
   with pytest.raises( RuntimeError ):
      CheckEmailRenderer.render_html(
         f'Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.\n\n'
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
   with pytest.raises( RuntimeError, match=COULD_NOT_FETCH_THE_PAGE ):
      CheckReportParser.subject_for( COULD_NOT_FETCH_THE_PAGE, 2 )


def Test_SendSummary_TestMessage_ExpectLoginAndSend(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )

   send_summary.send_summary(
      f'Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.\n\n'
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
   photo = AnimalDetailImage.source( AFRICA_SAVANNA, 'Warthog' )
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )

   send_summary.send_summary(
      CheckReport.heading( 'seasonalOffDisplay', date( 2026, 11, 7 ) ) + '\n\n'
      + CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 1 )
      + '\n  '
      + AppStringProvider.format( 'format.middleDotPair', first='Warthog', second=AFRICA_SAVANNA )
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
      f'Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.\n\n'
      + CheckReportParser.format_error_count( 0 )
      + '\n',
   )
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FailingSmtp )

   result = _run_main( monkeypatch, output, 0, 'app-password' )

   captured = capsys.readouterr()
   assert result == 2
   assert LOGIN_FAILED in captured.err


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
         f'Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.\n\n'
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
      f'Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.\n\ndetail\n\n'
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
      f'Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.\n\n'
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
   assert ZOO_HOURS not in captured.out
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
   assert html.count( GIFT_SHOPS ) == 2
   assert ATTRACTIONS_CLOSED_FOR_THE_SEASON not in html
   assert RESTAURANTS_CLOSED_FOR_THE_SEASON not in html
   assert GIFT_SHOPS_CLOSED_FOR_THE_SEASON not in html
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


def Test_Main_TestDeferEmail_ExpectReportWrittenWithoutSending(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   report = (
      f'Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.\n\n'
      + CheckReportParser.format_fixed_count( 1 )
      + '\n\n'
      + CheckReportParser.format_error_count( 0 )
      + '\n'
   )
   output = tmp_path / 'daily-check.txt'
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )
   monkeypatch.setattr( send_summary, 'run_check', lambda: CheckRun( report, 0 ) )
   monkeypatch.setattr(
      sys,
      'argv',
      [ 'fix', '--defer-email', '--output', str( output ) ],
   )

   result = send_summary.main()

   assert result == 0
   assert output.read_text() == report
   assert FakeSmtp.instances == []


def Test_Main_TestFixesNotMerged_ExpectEmailSaysNotMerged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   report = (
      f'Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.\n\n'
      + CheckReportParser.format_fixed_count( 22 )
      + '\n\n'
      + CheckReportParser.format_error_count( 0 )
      + '\n'
   )
   output = _output_file( tmp_path, report )
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )
   monkeypatch.setenv( send_summary.PASSWORD_VARIABLE, 'app-password' )
   monkeypatch.setattr(
      sys,
      'argv',
      [
         'fix',
         '--output',
         str( output ),
         '--exit-code',
         '0',
         '--save-result',
         'not-merged',
      ],
   )

   result = send_summary.main()
   sent = FakeSmtp.instances[ 0 ].sent
   plain = sent.get_body( preferencelist=( 'plain', ) ).get_content()
   html = sent.get_body( preferencelist=( 'html', ) ).get_content()
   not_merged = CheckReport.text( 'checks.status.fixesNotMerged' )
   matches = CheckReport.text( 'checks.status.websiteMatches' )

   assert result == 0
   assert not_merged in sent[ 'Subject' ]
   assert not_merged in plain
   assert not_merged in html
   assert matches not in html


def Test_Main_TestFixesMerged_ExpectWebsiteMatches(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   report = (
      f'Zoo Hours check for { DateValues.date_key_string( date( 2026, 11, 4 ) ) }.\n\n'
      + CheckReportParser.format_fixed_count( 22 )
      + '\n\n'
      + CheckReportParser.format_error_count( 0 )
      + '\n'
   )
   output = _output_file( tmp_path, report )
   FakeSmtp.instances = []
   monkeypatch.setattr( send_summary_module.smtplib, 'SMTP', FakeSmtp )
   monkeypatch.setenv( send_summary.PASSWORD_VARIABLE, 'app-password' )
   monkeypatch.setattr(
      sys,
      'argv',
      [
         'fix',
         '--output',
         str( output ),
         '--exit-code',
         '0',
         '--save-result',
         'merged',
      ],
   )

   result = send_summary.main()
   sent = FakeSmtp.instances[ 0 ].sent
   html = sent.get_body( preferencelist=( 'html', ) ).get_content()

   assert result == 0
   assert CheckReport.text( 'checks.status.websiteMatches' ) in html
   assert CheckReport.text( 'checks.status.fixesNotMerged' ) not in html
