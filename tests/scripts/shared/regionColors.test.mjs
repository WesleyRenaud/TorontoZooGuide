import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ScheduledTimelineView } from '../../../scripts/itinerary/panel/components/scheduledTimelineView.js';
import { RegionColors } from '../../../scripts/shared/regionColors.js';
import {
   createNode,
   installPanelRowsTestHooks,
} from '../helpers/panelRowsTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const FRONT_COURTYARD = 'Front Courtyard';
const WILDLIFE_SCIENCE_CAMPUS = 'Wildlife Science Campus';

installPanelRowsTestHooks();


test('Test_ResolveRegionNameForExhibit_TestAfricaSavanna_ExpectAfrica', () => {
   const exhibit = AFRICA_SAVANNA;

   const region = RegionColors.resolveRegionNameForExhibit(exhibit);

   assert.equal(region, RegionColors.EXHIBIT_REGION_BY_NAME[exhibit.toLowerCase()]);
});


test('Test_ResolveRegionNameForExhibit_TestAmericasRuins_ExpectAmericas', () => {
   const exhibit = TestPlaces.exhibits.AMERICAS_OUTDOOR_MAYAN_TEMPLE_RUINS;

   const region = RegionColors.resolveRegionNameForExhibit(exhibit);

   assert.equal(region, RegionColors.EXHIBIT_REGION_BY_NAME[exhibit.toLowerCase()]);
});


test('Test_ResolveRegionNameForExhibit_TestKidsZoo_ExpectDiscoveryZone', () => {
   const exhibit = TestPlaces.exhibits.KIDS_ZOO;

   const region = RegionColors.resolveRegionNameForExhibit(exhibit);

   assert.equal(region, RegionColors.EXHIBIT_REGION_BY_NAME[exhibit.toLowerCase()]);
});


test('Test_ResolveRegionNameForExhibit_TestUnknown_ExpectEmpty', () => {
   const exhibit = 'Unknown Exhibit';

   const region = RegionColors.resolveRegionNameForExhibit(exhibit);

   assert.equal(region, '');
});


test('Test_ResolveRegionNameForExhibit_TestEmpty_ExpectEmpty', () => {
   const exhibit = '';

   const region = RegionColors.resolveRegionNameForExhibit(exhibit);

   assert.equal(region, exhibit);
});


test('Test_ResolveRegionNameForExhibit_TestBlank_ExpectEmpty', () => {
   const exhibit = '   ';

   const region = RegionColors.resolveRegionNameForExhibit(exhibit);

   assert.equal(region, '');
});


test('Test_ResolveRegionColorSlug_TestAfrica_ExpectSlug', () => {
   const region = 'Africa';

   const slug = RegionColors.resolveRegionColorSlug(region);

   assert.equal(slug, RegionColors.REGION_COLOR_SLUGS[region]);
});


test('Test_ResolveRegionColorSlug_TestEmpty_ExpectEmpty', () => {
   const region = '';

   const slug = RegionColors.resolveRegionColorSlug(region);

   assert.equal(slug, region);
});


test('Test_ResolveRegionColorSlug_TestBlank_ExpectEmpty', () => {
   const region = '   ';

   const slug = RegionColors.resolveRegionColorSlug(region);

   assert.equal(slug, '');
});


test('Test_ResolveRegionColorSlugForExhibit_TestCanadianDomain_ExpectSlug', () => {
   const exhibit = TestPlaces.exhibits.CANADIAN_DOMAIN;

   const slug = RegionColors.resolveRegionColorSlugForExhibit(exhibit);

   assert.equal(slug, RegionColors.REGION_COLOR_SLUGS[exhibit]);
});


test('Test_ResolveRegionColorSlug_TestFrontCourtyard_ExpectSlug', () => {
   const region = FRONT_COURTYARD;

   const slug = RegionColors.resolveRegionColorSlug(region);

   assert.equal(slug, RegionColors.REGION_COLOR_SLUGS[region]);
});


test('Test_ResolveRegionColorSlug_TestWildlifeScienceCampus_ExpectSlug', () => {
   const region = WILDLIFE_SCIENCE_CAMPUS;

   const slug = RegionColors.resolveRegionColorSlug(region);

   assert.equal(slug, RegionColors.REGION_COLOR_SLUGS[region]);
});


test('Test_ResolveRegionColorSlugForScheduledItem_TestExhibit_ExpectSlug', () => {
   const exhibit = AFRICA_SAVANNA;
   const item = {
      species: AFRICAN_LION,
      exhibit,
   };

   const slug = RegionColors.resolveRegionColorSlugForScheduledItem(item);

   assert.equal(slug, RegionColors.resolveRegionColorSlugForExhibit(exhibit));
});


test('Test_ResolveRegionColorSlugForScheduledItem_TestFrontCourtyard_ExpectSlug', () => {
   const region = FRONT_COURTYARD;
   const item = {
      name: TestPlaces.transportation.ZOOMMOBILE,
      region,
   };

   const slug = RegionColors.resolveRegionColorSlugForScheduledItem(item);

   assert.equal(slug, RegionColors.REGION_COLOR_SLUGS[region]);
});


test('Test_ResolveRegionColorSlugForScheduledItem_TestWildlifeCampus_ExpectSlug', () => {
   const region = WILDLIFE_SCIENCE_CAMPUS;
   const item = {
      name: 'Greenhouse',
      region,
   };

   const slug = RegionColors.resolveRegionColorSlugForScheduledItem(item);

   assert.equal(slug, RegionColors.REGION_COLOR_SLUGS[region]);
});


test('Test_ResolveRegionColorSlugForScheduledItem_TestLocation_ExpectSlug', () => {
   const location = TestPlaces.exhibits.AUSTRALASIA_PAVILION;
   const item = {
      name: 'Komodo Dragon',
      location,
   };

   const slug = RegionColors.resolveRegionColorSlugForScheduledItem(item);

   assert.equal(slug, RegionColors.resolveRegionColorSlugForExhibit(location));
});


test('Test_ResolveRegionColorSlugForScheduledItem_TestNameOnly_ExpectEmpty', () => {
   const item = {
      name: AFRICAN_LION,
   };

   const slug = RegionColors.resolveRegionColorSlugForScheduledItem(item);

   assert.equal(slug, '');
});


test('Test_ApplyRegionColorsToElement_TestSlug_ExpectClassAndData', () => {
   const pill = createNode('div');
   const slug = RegionColors.REGION_COLOR_SLUGS.Americas;

   const applied = RegionColors.applyRegionColorsToElement(pill, slug);

   assert.equal(applied, true);
   assert.equal(pill.getAttribute('data-region-slug'), slug);
   assert.ok(pill.classList.contains('itinerary-day-scheduled-pill--region-colored'));
   assert.ok(pill.classList.contains(`itinerary-day-scheduled-pill--region-${slug}`));
});


test('Test_MakeScheduledPill_TestAnimalExhibit_ExpectRegionColored', () => {
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const minutes = 30;

   const pill = ScheduledTimelineView.makeScheduledPill(species, minutes, {
      item: {
         species,
         exhibit,
      },
   });
   const slug = RegionColors.resolveRegionColorSlugForExhibit(exhibit);

   assert.ok(pill);
   assert.ok(pill.classList.contains('itinerary-day-scheduled-pill--region-colored'));
   assert.ok(pill.classList.contains(`itinerary-day-scheduled-pill--region-${slug}`));
   assert.equal(pill.getAttribute('data-region-slug'), slug);
});


test('Test_MakeScheduledPill_TestNonAnimal_ExpectUncolored', () => {
   const name = 'Lunch';
   const minutes = 40;

   const pill = ScheduledTimelineView.makeScheduledPill(name, minutes, {
      item: {
         event_type: 'lunch',
      },
   });

   assert.ok(pill);
   assert.equal(
      pill.classList.contains('itinerary-day-scheduled-pill--region-colored'),
      false
   );
});
