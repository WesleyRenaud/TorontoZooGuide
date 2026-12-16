import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { WizardDraft } from '../../../../scripts/itinerary/wizard/wizardDraft.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;

test('Test_BuildWizardDraft_TestDateChange_ExpectTimesPreserved', () => {
   const arrivalTime = ZooClockTimeHelper.timeKeyString(9, 15);
   const departureTime = ZooClockTimeHelper.timeKeyString(17, 0);
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const attraction = TestPlaces.attractions.CONSERVATION_CAROUSEL;
   const currentDate = VisitDateValidator.isoDateString(2026, 6, 13);
   const nextDate = VisitDateValidator.isoDateString(2026, 6, 15);
   const source = {
      date: currentDate,
      arrivalTime,
      departureTime,
      animals: [animal],
      attractions: [attraction],
      guardiansTalks: [],
      wildEncounters: [],
      events: [],
   };

   const draft = WizardDraft.buildWizardDraft(source, { date: nextDate });

   assert.deepEqual(draft, {
      date: nextDate,
      arrivalTime,
      departureTime,
      animals: [animal],
      attractions: [attraction],
      guardiansTalks: source.guardiansTalks,
      wildEncounters: source.wildEncounters,
      transportations: [],
      transportationStations: [],
      events: source.events,
   });
});


test('Test_BuildWizardDraft_TestTransportations_ExpectPreserved', () => {
   const date = VisitDateValidator.isoDateString(2026, 8, 17);
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const transportation = { name: TestPlaces.transportation.ZOOMMOBILE, added_as_attraction: true };
   const source = {
      date,
      animals: [animal],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
      transportations: [transportation],
      events: [],
   };

   const draft = WizardDraft.buildWizardDraft(source);

   assert.deepEqual(draft, {
      date,
      arrivalTime: '',
      departureTime: '',
      animals: [animal],
      attractions: source.attractions,
      guardiansTalks: source.guardiansTalks,
      wildEncounters: source.wildEncounters,
      transportations: [transportation],
      transportationStations: [],
      events: source.events,
   });
});
