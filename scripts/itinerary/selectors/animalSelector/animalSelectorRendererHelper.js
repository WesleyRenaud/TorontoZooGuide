import { AnimalSelectorModel } from './animalSelectorModel.js';
import { WarningBuilder } from '../../../assets/warningBuilder.js';
import { Strings } from '../../../strings.js';

export class AnimalSelectorRendererHelper {
   static createLikelihoodWarning(level) {
      if (!level) {
         return null;
      }

      const message = AnimalSelectorRendererHelper._likelihoodMessage(level);
      const warning = document.createElement('span');
      warning.className = `itin-likelihood-warning ${level}`;
      warning.title = message;
      warning.setAttribute('role', 'img');
      warning.setAttribute('aria-label', message);
      warning.appendChild(WarningBuilder.createWarningIcon({ ariaHidden: true }));

      return warning;
   }

   static _likelihoodMessage(level) {
      if (level === AnimalSelectorModel.LOW_LIKELIHOOD_LEVEL) {
         return Strings.itinerary.selectors.lowVisibilityHint;
      }

      return Strings.itinerary.confirmation.animalMayBeOffDisplay;
   }
}
