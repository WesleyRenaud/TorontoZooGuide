import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { WizardController } from '../../../../scripts/itinerary/wizard/wizardController.js';
import { ItineraryWizardStore } from '../../../../scripts/itinerary/wizard/itineraryWizardStore.js';
import { WizardStepConfigs } from '../../../../scripts/itinerary/wizard/wizardStepConfigs.js';
import { Strings } from '../../../../scripts/strings.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { createDomNode } from '../../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { createLocalStorageMock } from '../../helpers/localStorageMock.mjs';
import { makeNoonDate } from '../../helpers/visitDateMock.mjs';
import { createStubStepController, syncedSelection } from '../../helpers/wizardTestFixtures.mjs';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { ItineraryCardModal } from '../../../../scripts/itinerary/itineraryCardModal.js';
import {
   ItinerarySaveIssueItemType,
} from '../../../../scripts/shared/enums/itinerarySaveIssueItemType.js';
import { StorageKeys } from '../../../../scripts/itinerary/storageKeys.js';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);
const _year = 2026;
const _juneIndex = 5;
const _day = 15;
const _animalsStep = 'animals';


installDomTestHooks({
   before: () => {
      globalThis.localStorage = createLocalStorageMock();
   },
   after: () => {
      delete globalThis.localStorage;
   },
});


const _animalsKey = 'animals';
const _regionsStep = 'regions';
const _dateStep = 'date';


test('Test_OpenItineraryWizard_TestMissingMount_ExpectNoOp', async () => {
   const mountEl = null;

   await assert.doesNotReject(async () => {
      await WizardController.openItineraryWizard({ mountEl });
   });
});


test('Test_OpenItineraryWizard_TestDepsWiring_ExpectShowsStartStep', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const shownSteps = [];
   const synced = [];
   const animal = { species: 'Lion', exhibit: 'Africa' };

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => ({
            isActive: true,
            animals: [animal],
         }),
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: () => createStubStepController('date', shownSteps),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsStep,
               prevStepKey: 'regions',
               nextStepKey: null,
               factory: () => createStubStepController(_animalsStep, shownSteps),
            },
         ],
         finalizeWizard: async () => ({}),
         showConfirmPopup: () => {},
         syncAnimalDraft: (itinerary) => {
            synced.push(itinerary);
         },
      },
   });

   assert.deepEqual(shownSteps, [_animalsStep]);
   assert.equal(synced.length, 1);
});


test('Test_OpenItineraryWizard_TestDateStep_ExpectWizardStatePassedAsItinerary', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const wizard = ItineraryWizardStore.createItineraryWizardState({});
   const dateStepOptions = [];

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => wizard,
         createDateStepController: (options) => {
            dateStepOptions.push(options);
            return { show() {} };
         },
         selectionStepConfigs: [],
         finalizeWizard: async () => ({}),
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });

   assert.equal(dateStepOptions.at(Position.FIRST).itinerary, wizard.state);
});


test('Test_OpenItineraryWizard_TestCloseWithoutChanges_ExpectClearsMount', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   mountEl.appendChild(createDomNode('div', 'keep'));
   let closeHandler = null;

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: ({ onClose }) => {
            closeHandler = onClose;
            return {
               show() {},
               getDate: () => null,
            };
         },
         selectionStepConfigs: [],
         finalizeWizard: async () => ({}),
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();

   assert.equal(mountEl.children.length, 0);
});


test('Test_OpenItineraryWizard_TestCloseWithUnsavedChanges_ExpectSavePrompt', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const popups = [];
   let closeHandler = null;
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const selectedDate = makeNoonDate(_year, _juneIndex, _day);

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => selectedDate,
         createWizardState: () => {
            const wizard = ItineraryWizardStore.createItineraryWizardState({
               date: '',
               animals: [],
            });
            wizard.updateSelection(_animalsStep, [animal]);
            return wizard;
         },
         createDateStepController: ({ onClose }) => {
            closeHandler = onClose;
            return {
               show() {},
               getDate: () => selectedDate,
            };
         },
         selectionStepConfigs: [],
         finalizeWizard: async () => ({}),
         showConfirmPopup: (config) => {
            popups.push(config);
         },
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();

   assert.equal(popups.length, 1);
   assert.equal(popups[Position.FIRST].title, Strings.itinerary.confirmation.saveChangesTitle);
   assert.equal(typeof popups[Position.FIRST].onConfirm, 'function');
   assert.equal(typeof popups[Position.FIRST].onCancel, 'function');
   assert.equal(typeof popups[Position.FIRST].onDismiss, 'function');
});


test('Test_OpenItineraryWizard_TestFinishWithChanges_ExpectFinalize', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let finishHandler = null;
   const finalized = [];
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const selectedDate = makeNoonDate(_year, _juneIndex, _day);

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => selectedDate,
         createWizardState: () => {
            const wizard = ItineraryWizardStore.createItineraryWizardState({
               date: '',
               animals: [],
            });
            wizard.updateSelection(_animalsStep, [animal]);
            return wizard;
         },
         createDateStepController: ({ onFinish }) => {
            finishHandler = onFinish;
            return {
               show() {},
               getDate: () => selectedDate,
            };
         },
         selectionStepConfigs: [],
         finalizeWizard: async (draft, el) => {
            finalized.push({ draft, el });
            return {};
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   await finishHandler?.(selectedDate);

   assert.equal(finalized.length, 1);
   assert.equal(finalized[Position.FIRST].el, mountEl);
});


test('Test_OpenItineraryWizard_TestFinishOverrideNullSelection_ExpectSkipsUpdate', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let finishHandler = null;
   let wizard = null;
   const originalBuild = WizardStepConfigs.buildSelectionStepHandlers;
   let capturedFinish = null;
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const visitDate = DATE_2026_06_15;
   WizardStepConfigs.buildSelectionStepHandlers = (options) => {
      capturedFinish = options.finish;
      return originalBuild(options);
   };

   using cleanup = deferCleanup(() => {
      WizardStepConfigs.buildSelectionStepHandlers = originalBuild;
   });

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => {
            wizard = ItineraryWizardStore.createItineraryWizardState({
               date: visitDate,
               animals: [animal],
            });
            return wizard;
         },
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsStep,
               factory: ({ onFinish }) => {
                  finishHandler = onFinish;
                  return {
                     show() {},
                     getSelectionSnapshot: async () => wizard.state.animals,
                     shouldSkipClosingSelectionSync: () => false,
                  };
               },
            },
         ],
         finalizeWizard: async () => ({}),
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });

   await capturedFinish({ animals: null });

   assert.equal(typeof capturedFinish, 'function');
   assert.deepEqual(wizard.state.animals, [animal]);
   assert.equal(typeof finishHandler, 'function');
});


test('Test_Syncs_TestSyncsTheActiveSelectionStepDraftBeforePrompting_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const popupConfigs = [];
   let closeHandler = null;
   const selectedAnimals = [{
      species: AFRICAN_LION,
      exhibit: AFRICA_SAVANNA,
   }];

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({
            date: '',
            animals: [],
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
         }),
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsKey,
               factory: ({ onClose }) => {
                  closeHandler = onClose;
                  return {
                     show() {},
                     getSelectionSnapshot: async () => selectedAnimals,
                     shouldSkipClosingSelectionSync: () => false,
                  };
               },
            },
         ],
         finalizeWizard: async () => {},
         showConfirmPopup: (config) => {
            popupConfigs.push(config);
         },
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();

   assert.equal(popupConfigs.length, 1);
});


test('Test_Confirming_TestConfirmingTheSavePromptFinishesTheWizard_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const finishCalls = [];
   let closeHandler = null;
   let popupConfig = null;
   const selectedDate = makeNoonDate(_year, _juneIndex, _day);

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => selectedDate,
         createWizardState: () => {
            const wizard = ItineraryWizardStore.createItineraryWizardState({
               date: '',
               animals: [],
               attractions: [],
               guardiansTalks: [],
               wildEncounters: [],
            });

            wizard.updateSelection(_animalsKey, syncedSelection());
            return wizard;
         },
         createDateStepController: ({ onClose }) => {
            closeHandler = onClose;
            return {
               show() {},
               getDate: () => selectedDate,
            };
         },
         selectionStepConfigs: [],
         finalizeWizard: async (draft) => {
            finishCalls.push(draft);
            return draft;
         },
         showConfirmPopup: (config) => {
            popupConfig = config;
         },
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();
   popupConfig?.onConfirm?.();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(finishCalls.length, 1);
   assert.equal(finishCalls[Position.FIRST].animals.length, 1);
});


test('Test_Discarding_TestDiscardingFromTheSavePromptClosesTheWizard_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let closeHandler = null;
   let popupConfig = null;
   const selectedDate = makeNoonDate(_year, _juneIndex, _day);
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => selectedDate,
         createWizardState: () => {
            const wizard = ItineraryWizardStore.createItineraryWizardState({
               date: '',
               animals: [],
               attractions: [],
               guardiansTalks: [],
               wildEncounters: [],
            });

            wizard.updateSelection(_animalsKey, syncedSelection());
            return wizard;
         },
         createDateStepController: ({ onClose }) => {
            closeHandler = onClose;
            return {
               show() {},
               getDate: () => selectedDate,
            };
         },
         selectionStepConfigs: [],
         finalizeWizard: async () => {},
         showConfirmPopup: (config) => {
            popupConfig = config;
         },
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();
   popupConfig.onDismiss();

   assert.equal(mountEl.children.length, 1);

   popupConfig.onCancel();

   assert.equal(mountEl.children.length, 0);
});


test('Test_Selection_TestSelectionFinishHandlersFinalizeTheWizard_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const finishCalls = [];
   let finishHandler = null;
   const selectedAnimals = syncedSelection();
   const visitDate = DATE_2026_06_15;

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({
            date: visitDate,
            animals: [],
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
         }),
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsKey,
               factory: ({ onFinish }) => {
                  finishHandler = onFinish;
                  return { show() {} };
               },
            },
         ],
         finalizeWizard: async (draft) => {
            finishCalls.push(draft);
            return draft;
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   finishHandler?.(selectedAnimals);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(finishCalls.length, 1);
   assert.deepEqual(finishCalls[Position.FIRST].animals, selectedAnimals);
});


test('Test_Cancelling_TestCancellingFinishLeavesAnimalSelectionsWhenIssuesHave_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const popupConfigs = [];
   const stepShows = [];
   let finishHandler = null;
   let closeHandler = null;
   let wizard = null;
   const lion = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const cheetah = { species: TestPlaces.animals.CHEETAH, exhibit: AFRICA_SAVANNA };
   let selectionSnapshot = [lion];
   const visitDate = DATE_2026_06_15;

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => ({
            date: visitDate,
            animals: [lion],
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
         }),
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: (existing) => {
            wizard = ItineraryWizardStore.createItineraryWizardState(existing);
            return wizard;
         },
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsKey,
               factory: ({ onFinish, onClose }) => {
                  finishHandler = onFinish;
                  closeHandler = onClose;
                  return {
                     show() {
                        stepShows.push(_animalsStep);
                        selectionSnapshot = [...wizard.state.animals];
                     },
                     getSelectionSnapshot: async () => selectionSnapshot,
                     shouldSkipClosingSelectionSync: () => false,
                  };
               },
            },
         ],
         finalizeWizard: async () => ({ cancelled: true, issues: [] }),
         showConfirmPopup: (config) => {
            popupConfigs.push(config);
         },
         syncAnimalDraft: () => {},
      },
   });
   selectionSnapshot = [lion, cheetah];
   finishHandler?.(selectionSnapshot);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(wizard.state.animals.length, 2);
   assert.ok(stepShows.length >= 2);

   await closeHandler?.();

   assert.equal(popupConfigs.length, 1);
   assert.equal(
      popupConfigs[Position.FIRST].title,
      Strings.itinerary.confirmation.saveChangesTitle
   );
});


test('Test_Cancelling_TestCancellingALongWaitWarningRemovesOnlyThe_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let finishHandler = null;
   let wizard = null;
   let applyDate = null;
   const visitDate = VisitDateValidator.isoDateString(2026, 7, 28);
   const kangarooName = TestPlaces.animals.WESTERN_GREY_KANGAROO;
   const tortoiseName = 'Aldabra Tortoise';
   const kangarooStart = ZooClockTimeHelper.displayString(11, 0);
   const talksStep = 'guardiansTalks';

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: talksStep,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, 6, 28),
         createWizardState: (existing) => {
            wizard = ItineraryWizardStore.createItineraryWizardState(existing ?? {
               date: '',
               animals: [],
               attractions: [],
               guardiansTalks: [],
               wildEncounters: [],
            });
            return wizard;
         },
         createDateStepController: ({ onSave }) => {
            applyDate = onSave;
            return { show() {} };
         },
         selectionStepConfigs: [
            {
               stepKey: talksStep,
               selectionKey: talksStep,
               factory: ({ onFinish }) => {
                  finishHandler = onFinish;
                  return {
                     show() {},
                     getSelectionSnapshot: async () => wizard.state.guardiansTalks,
                     shouldSkipClosingSelectionSync: () => false,
                  };
               },
            },
         ],
         finalizeWizard: async (draft) => {
            assert.equal(draft.date, visitDate);
            assert.equal(draft.guardiansTalks.length, 2);
            return {
               cancelled: true,
               issues: [{
                  type: 'fixedTimeItemLongWait',
                  items: [{
                     name: kangarooName,
                     item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                     start_time: kangarooStart,
                     end_time: ZooClockTimeHelper.displayString(11, 30),
                  }],
               }],
            };
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   applyDate?.(visitDate);
   wizard.updateSelection(talksStep, [
      { name: kangarooName, start_time: kangarooStart },
      { name: tortoiseName, start_time: ZooClockTimeHelper.displayString(14, 0) },
   ]);
   finishHandler?.(wizard.state.guardiansTalks);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(wizard.state.date, visitDate);
   assert.deepEqual(
      wizard.state.guardiansTalks.map((talk) => talk.name),
      [tortoiseName]
   );
});


test('Test_Skips_TestSkipsSaveWhenFinishingWithoutSelectionChanges_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const finalizeCalls = [];
   let finishHandler = null;
   const existingAnimals = syncedSelection();
   const visitDate = DATE_2026_06_15;
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => ({
            date: visitDate,
            animals: existingAnimals,
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
            isActive: true,
         }),
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: (existing) => ItineraryWizardStore.createItineraryWizardState(existing),
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsKey,
               factory: ({ onFinish }) => {
                  finishHandler = onFinish;
                  return {
                     show() {},
                     getSelectionSnapshot: async () => existingAnimals,
                     shouldSkipClosingSelectionSync: () => false,
                  };
               },
            },
         ],
         finalizeWizard: async (draft) => {
            finalizeCalls.push(draft);
            return draft;
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   finishHandler?.(existingAnimals);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(finalizeCalls.length, 0);
   assert.equal(mountEl.children.length, 0);
});


test('Test_Saves_TestSavesWhenFinishingAfterSelectionChanges_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const finalizeCalls = [];
   let finishHandler = null;
   const existingAnimals = syncedSelection();
   const cheetah = { species: TestPlaces.animals.CHEETAH, exhibit: AFRICA_SAVANNA };
   const nextAnimals = [
      ...existingAnimals,
      cheetah,
   ];
   const visitDate = DATE_2026_06_15;

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => ({
            date: visitDate,
            animals: existingAnimals,
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
            isActive: true,
         }),
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: (existing) => ItineraryWizardStore.createItineraryWizardState(existing),
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsKey,
               factory: ({ onFinish }) => {
                  finishHandler = onFinish;
                  return {
                     show() {},
                     getSelectionSnapshot: async () => nextAnimals,
                     shouldSkipClosingSelectionSync: () => false,
                  };
               },
            },
         ],
         finalizeWizard: async (draft) => {
            finalizeCalls.push(draft);
            return draft;
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   finishHandler?.(nextAnimals);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(finalizeCalls.length, 1);
   assert.deepEqual(finalizeCalls[Position.FIRST].animals, nextAnimals);
});


test('Test_HandleEscape_TestNoUnsavedChanges_ExpectWizardClosed', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const dateController = {
      show() {},
      getDate: () => null,
   };

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: () => dateController,
         selectionStepConfigs: [],
         finalizeWizard: async () => {},
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   const event = {
      key: 'Escape',
      defaultPrevented: false,
      preventDefault() { this.defaultPrevented = true; },
      stopPropagation() { this.propagationStopped = true; },
   };

   ItineraryCardModal.handleDocumentKeydown(event);

   assert.equal(event.defaultPrevented, true);
   assert.equal(mountEl.children.length, 0);
});


test('Test_Does_TestDoesNotPromptWhenClosingAfterADate_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const popupConfigs = [];
   let closeHandler = null;
   const selectedDate = makeNoonDate(_year, _juneIndex, _day);
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => selectedDate,
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({
            date: '',
            animals: [],
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
         }),
         createDateStepController: ({ onClose }) => {
            closeHandler = onClose;
            return {
               show() {},
               getDate: () => selectedDate,
            };
         },
         selectionStepConfigs: [],
         finalizeWizard: async () => {},
         showConfirmPopup: (config) => {
            popupConfigs.push(config);
         },
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();

   assert.equal(popupConfigs.length, 0);
   assert.equal(mountEl.children.length, 0);
});


test('Test_Skips_TestSkipsDateDraftSyncWhenThePickerDate_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const popupConfigs = [];
   let closeHandler = null;
   const selectedDate = makeNoonDate(_year, _juneIndex, _day);
   const visitDate = DATE_2026_06_15;

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => selectedDate,
         createWizardState: () => {
            const wizard = ItineraryWizardStore.createItineraryWizardState({
               date: visitDate,
               animals: [],
               attractions: [],
               guardiansTalks: [],
               wildEncounters: [],
            });

            wizard.updateSelection(_animalsStep, syncedSelection());
            return wizard;
         },
         createDateStepController: ({ onClose }) => {
            closeHandler = onClose;
            return {
               show() {},
               getDate: () => selectedDate,
            };
         },
         selectionStepConfigs: [],
         finalizeWizard: async () => {},
         showConfirmPopup: (config) => {
            popupConfigs.push(config);
         },
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();

   assert.equal(popupConfigs.length, 1);
});


test('Test_Skips_TestSkipsSelectionDraftSyncWhenTheStepReports_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const popupConfigs = [];
   let closeHandler = null;

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => {
            const wizard = ItineraryWizardStore.createItineraryWizardState({
               date: '',
               animals: [],
               attractions: [],
               guardiansTalks: [],
               wildEncounters: [],
            });

            wizard.updateSelection(_animalsStep, syncedSelection());
            return wizard;
         },
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsStep,
               factory: ({ onClose }) => {
                  closeHandler = onClose;
                  return {
                     show() {},
                     getSelectionSnapshot: async () => syncedSelection(),
                     shouldSkipClosingSelectionSync: () => true,
                  };
               },
            },
         ],
         finalizeWizard: async () => {},
         showConfirmPopup: (config) => {
            popupConfigs.push(config);
         },
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();

   assert.equal(popupConfigs.length, 1);
});


test('Test_Finalize_TestFinalizeOnDoneConsumesPendingValidationAndClearsThe_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let finishHandler = null;
   const selectedAnimals = syncedSelection();
   const visitDate = DATE_2026_06_15;
   const savedItinerary = {
      date: visitDate,
      animals: selectedAnimals,
      isActive: true,
   };
   let finishOnDoneCalls = 0;
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({
            date: visitDate,
            animals: [],
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
         }),
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsStep,
               factory: ({ onFinish }) => {
                  finishHandler = onFinish;
                  return { show() {} };
               },
            },
         ],
         finalizeWizard: async (_draft, mount, options) => {
            mount.replaceChildren();
            options.onDone?.(savedItinerary);
            finishOnDoneCalls += 1;
            return savedItinerary;
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   finishHandler?.(selectedAnimals);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(finishOnDoneCalls, 1);
   assert.equal(mountEl.children.length, 0);
});


test('Test_No_TestNoOpsWhenMountElIsMissing_ExpectOk', async () => {
   const mountEl = null;

   await assert.doesNotReject(async () => {
      await WizardController.openItineraryWizard({ mountEl });
   });
});


test('Test_Shows_TestShowsTheResolvedStartStepWithInjectedControllers_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const shownSteps = [];
   const dateController = createStubStepController(_dateStep, shownSteps);

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: () => dateController,
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsKey,
               prevStepKey: _regionsStep,
               nextStepKey: 'attractions',
               factory: () => createStubStepController(_animalsStep, shownSteps),
            },
         ],
         finalizeWizard: async () => {},
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });

   assert.deepEqual(shownSteps, [_animalsStep]);
});


test('Test_Closes_TestClosesImmediatelyWhenThereAreNoUnsavedChanges_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let closeHandler = null;
   const dateController = {
      show() {},
      getDate: () => null,
   };
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: ({ onClose }) => {
            closeHandler = onClose;
            return dateController;
         },
         selectionStepConfigs: [],
         finalizeWizard: async () => {},
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();

   assert.equal(mountEl.children.length, 0);
});


test('Test_Syncs_TestSyncsAnimalDraftStateForAnActiveItinerary_ExpectOk', async () => {
   const syncedItineraries = [];
   const mountEl = createDomNode('div', 'wizard-mount');
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const visitDate = DATE_2026_06_15;

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => ({
            isActive: true,
            date: visitDate,
            animals: [animal],
         }),
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [],
         finalizeWizard: async () => {},
         showConfirmPopup: () => {},
         syncAnimalDraft: (itinerary) => {
            syncedItineraries.push(itinerary);
         },
      },
   });

   assert.equal(syncedItineraries.length, 1);
});


test('Test_Clears_TestClearsStaleRegionSelectionStorageWhenOpeningWithout_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const exhibit = AFRICA_SAVANNA;
   localStorage.setItem(
      StorageKeys.SELECTED_EXHIBITS_KEY,
      JSON.stringify([exhibit])
   );

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => ({
            date: '',
            animals: [],
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
            isActive: false,
         }),
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [],
         finalizeWizard: async () => {},
         syncAnimalDraft: () => {},
      },
   });

   assert.equal(localStorage.getItem(StorageKeys.SELECTED_EXHIBITS_KEY), null);
});


test('Test_Prompts_TestPromptsToSaveWhenClosingWithUnsavedChanges_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const popupConfigs = [];
   let closeHandler = null;
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const selectedDate = makeNoonDate(_year, _juneIndex, _day);

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => selectedDate,
         createWizardState: () => {
            const wizard = ItineraryWizardStore.createItineraryWizardState({
               date: '',
               animals: [],
               attractions: [],
               guardiansTalks: [],
               wildEncounters: [],
            });

            wizard.updateSelection(_animalsKey, [animal]);

            return wizard;
         },
         createDateStepController: ({ onClose }) => {
            closeHandler = onClose;
            return {
               show() {},
               getDate: () => selectedDate,
            };
         },
         selectionStepConfigs: [],
         finalizeWizard: async () => {},
         showConfirmPopup: (config) => {
            popupConfigs.push(config);
         },
         syncAnimalDraft: () => {},
      },
   });
   await closeHandler?.();

   assert.equal(popupConfigs.length, 1);
   assert.equal(
      popupConfigs[Position.FIRST].title,
      Strings.itinerary.confirmation.saveChangesTitle
   );
});


test('Test_Closes_TestClosesWithoutPromptingAfterRevisitingRegionsOnAn_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const popupConfigs = [];
   let saveHandler = null;
   let closeHandler = null;
   const visitDate = VisitDateValidator.isoDateString(2026, 7, 4);
   const existingAnimals = [
      { species: TestPlaces.animals.RED_PANDA, exhibit: TestPlaces.exhibits.EURASIA_WILDS },
   ];
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => ({
            isActive: true,
            date: visitDate,
            animals: existingAnimals,
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
         }),
         resolveEarliestVisitDate: async () => makeNoonDate(_year, 6, 4),
         createWizardState: (existing = {}) => ItineraryWizardStore.createItineraryWizardState(existing),
         createDateStepController: ({ onSave, onClose }) => {
            saveHandler = onSave;
            closeHandler = onClose;
            return { show() {} };
         },
         selectionStepConfigs: [
            {
               stepKey: _regionsStep,
               selectionKey: _animalsKey,
               preserveOnInvalid: true,
               factory: ({ onClose }) => {
                  closeHandler = onClose;
                  return {
                     show() {},
                     getSelectionSnapshot: async () => existingAnimals,
                     shouldSkipClosingSelectionSync: () => true,
                  };
               },
            },
         ],
         finalizeWizard: async () => {},
         showConfirmPopup: (config) => {
            popupConfigs.push(config);
         },
         syncAnimalDraft: () => {},
      },
   });
   saveHandler?.(visitDate);
   await closeHandler?.();

   assert.equal(popupConfigs.length, 0);
   assert.equal(mountEl.children.length, 0);
});


test('Test_Date_TestDateSaveAdvancesToTheRegionsStep_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const shownSteps = [];
   let saveHandler = null;
   const visitDate = DATE_2026_06_15;

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: ({ onSave }) => {
            saveHandler = onSave;
            return {
               show() {
                  shownSteps.push(_dateStep);
               },
            };
         },
         selectionStepConfigs: [
            {
               stepKey: _regionsStep,
               selectionKey: _animalsKey,
               factory: () => ({
                  show() {
                     shownSteps.push(_regionsStep);
                  },
               }),
            },
         ],
         finalizeWizard: async () => {},
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   saveHandler?.(visitDate);

   assert.deepEqual(shownSteps, [_dateStep, _regionsStep]);
});


test('Test_Regions_TestRegionsFinishSavesWhenOnlyTheVisitDate_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let saveHandler = null;
   let regionsFinishHandler = null;
   const finishCalls = [];
   const existingAnimals = [
      { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA },
   ];
   const nextDate = DATE_2026_06_15;
   const existingDate = VisitDateValidator.isoDateString(2026, 6, 1);
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => ({
            isActive: true,
            date: existingDate,
            animals: existingAnimals,
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
         }),
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: (existing = {}) => ItineraryWizardStore.createItineraryWizardState(existing),
         createDateStepController: ({ onSave }) => {
            saveHandler = onSave;
            return { show() {} };
         },
         selectionStepConfigs: [
            {
               stepKey: _regionsStep,
               selectionKey: _animalsKey,
               preserveOnInvalid: true,
               factory: ({ onFinish }) => {
                  regionsFinishHandler = onFinish;
                  return {
                     show() {},
                     shouldSkipClosingSelectionSync: () => true,
                  };
               },
            },
         ],
         finalizeWizard: async (draft, mount, options) => {
            finishCalls.push({ draft, options });
            mount.replaceChildren();
            return draft;
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   saveHandler?.(nextDate);
   regionsFinishHandler?.(null);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(finishCalls.length, 1);
   assert.equal(finishCalls[Position.FIRST].draft.date, nextDate);
   assert.deepEqual(
      finishCalls[Position.FIRST].draft.animals.map((animal) => animal.species),
      existingAnimals.map((animal) => animal.species)
   );
   assert.equal(mountEl.children.length, 0);
});


test('Test_Selection_TestSelectionPrevHandlersReturnToThePreviousStep_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const shownSteps = [];
   let animalsPrevHandler = null;

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: () => ({
            show() {
               shownSteps.push(_dateStep);
            },
         }),
         selectionStepConfigs: [
            {
               stepKey: _regionsStep,
               selectionKey: _animalsKey,
               prevStepKey: _dateStep,
               nextStepKey: _animalsStep,
               factory: () => ({
                  show() {
                     shownSteps.push(_regionsStep);
                  },
               }),
            },
            {
               stepKey: _animalsStep,
               selectionKey: _animalsKey,
               prevStepKey: _regionsStep,
               factory: ({ onPrev }) => {
                  animalsPrevHandler = onPrev;
                  return {
                     show() {
                        shownSteps.push(_animalsStep);
                     },
                  };
               },
            },
         ],
         finalizeWizard: async () => {},
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   animalsPrevHandler?.([]);

   assert.deepEqual(shownSteps, [_animalsStep, _regionsStep]);
});


test('Test_Loads_TestLoadsDefaultSelectionStepConfigsWhenNoneAre_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const shownSteps = [];

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: () => ({
            show() {
               shownSteps.push(_dateStep);
            },
         }),
         loadSelectionStepConfigs: async () => ([
            {
               stepKey: _regionsStep,
               selectionKey: _animalsKey,
               factory: () => ({
                  show() {
                     shownSteps.push(_regionsStep);
                  },
               }),
            },
         ]),
         finalizeWizard: async () => {},
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });

   assert.deepEqual(shownSteps, [_dateStep]);
});


test('Test_Finish_TestFinishAfterSelectionChangesClearsTheWizardOverlay_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let finishHandler = null;
   const selectedAnimals = syncedSelection();
   const finalizeCalls = [];
   const visitDate = DATE_2026_06_15;
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      startAt: _animalsStep,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({
            date: visitDate,
            animals: [],
            attractions: [],
            guardiansTalks: [],
            wildEncounters: [],
         }),
         createDateStepController: () => ({ show() {} }),
         selectionStepConfigs: [
            {
               stepKey: _animalsStep,
               selectionKey: _animalsKey,
               factory: ({ onFinish }) => {
                  finishHandler = onFinish;
                  return { show() {} };
               },
            },
         ],
         finalizeWizard: async (draft, mount) => {
            finalizeCalls.push(draft);
            mount.replaceChildren();
            return draft;
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   finishHandler?.(selectedAnimals);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(finalizeCalls.length, 1);
   assert.deepEqual(finalizeCalls[Position.FIRST].animals, selectedAnimals);
   assert.equal(mountEl.children.length, 0);
});


test('Test_Date_TestDateFinishSavesWhenOnlyTheVisitDate_ExpectOk', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let finishHandler = null;
   const finishCalls = [];
   const visitDate = DATE_2026_06_15;
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: ({ onFinish }) => {
            finishHandler = onFinish;
            return { show() {} };
         },
         selectionStepConfigs: [],
         finalizeWizard: async (draft, mount, options) => {
            finishCalls.push({ draft, options });
            mount.replaceChildren();
            return draft;
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   await finishHandler?.(visitDate);

   assert.equal(finishCalls.length, 1);
   assert.equal(finishCalls[Position.FIRST].draft.date, visitDate);
   assert.equal(mountEl.children.length, 0);
});


test('Test_Date_TestDateFinishSavesChangedVisitTimes_ExpectDraftTimes', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   let finishHandler = null;
   const finishCalls = [];
   const visitDate = DATE_2026_06_15;
   const arrivalTime = ZooClockTimeHelper.displayString(10, 0);
   const departureTime = ZooClockTimeHelper.displayString(16, 0);
   mountEl.appendChild(createDomNode('div', 'keep-until-close'));

   await WizardController.openItineraryWizard({
      mountEl,
      deps: {
         loadItinerary: async () => null,
         resolveEarliestVisitDate: async () => makeNoonDate(_year, _juneIndex, _day),
         createWizardState: () => ItineraryWizardStore.createItineraryWizardState({}),
         createDateStepController: ({ onFinish }) => {
            finishHandler = onFinish;
            return {
               show() {},
               getArrivalTime: () => arrivalTime,
               getDepartureTime: () => departureTime,
            };
         },
         selectionStepConfigs: [],
         finalizeWizard: async (draft, mount, options) => {
            finishCalls.push({ draft, options });
            mount.replaceChildren();
            return draft;
         },
         showConfirmPopup: () => {},
         syncAnimalDraft: () => {},
      },
   });
   await finishHandler?.(visitDate);

   assert.equal(finishCalls.length, 1);
   assert.equal(finishCalls[Position.FIRST].draft.arrivalTime, arrivalTime);
   assert.equal(finishCalls[Position.FIRST].draft.departureTime, departureTime);
});
