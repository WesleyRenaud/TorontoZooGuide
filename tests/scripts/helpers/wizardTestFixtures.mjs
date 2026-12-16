import { TestPlaces } from './testPlaces.mjs';

export function createStubStepController(stepKey, shownSteps) {
   return {
      show() {
         shownSteps.push(stepKey);
      },
      getSelectionSnapshot: async () => [],
      shouldSkipClosingSelectionSync: () => true,
   };
}

export function syncedSelection() {
   return [{ species: TestPlaces.animals.AFRICAN_LION, exhibit: TestPlaces.exhibits.AFRICA_SAVANNA }];
}
