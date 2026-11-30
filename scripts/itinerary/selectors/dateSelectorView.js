import { DateSelectorViewHelper } from './dateSelectorViewHelper.js';
import { OverlayModal } from '../../overlays/overlayModal.js';
import { Strings } from '../../strings.js';

export class DateSelectorView {
   static INPUT_ID = 'itinVisitDate';
   static LABEL_ID = 'itinVisitDateLabel';

   static buildDateSelectorView(strings = Strings) {
      const root = document.createElement('div');
      root.className = 'itin-overlay';

      const card = document.createElement('section');
      card.className = 'itin-card';
      card.setAttribute('role', 'dialog');
      card.setAttribute('aria-modal', 'true');
      card.setAttribute('aria-label', strings.itinerary.selectors.builderTitle);

      const topbar = document.createElement('div');
      topbar.className = 'itin-card-topbar itin-card-topbar-with-close';

      const topTitle = document.createElement('div');
      topTitle.className = 'itin-top-title';
      topTitle.textContent = strings.itinerary.selectors.builderTitle;

      const closeButtonEl = DateSelectorViewHelper.createButton({
         className: 'itin-close',
         text: strings.common.closeSymbol,
         ariaLabel: strings.itinerary.aria.closeBuilder,
      });

      topbar.append(topTitle, closeButtonEl);

      const body = document.createElement('div');
      body.className = 'itin-card-body';

      const heading = document.createElement('h2');
      heading.className = 'itin-h1';
      heading.textContent = strings.itinerary.selectors.titleDate;

      const subtitle = document.createElement('p');
      subtitle.className = 'itin-subtitle';
      subtitle.textContent = strings.itinerary.selectors.visitDateSubtitle;

      const fieldLabel = document.createElement('label');
      fieldLabel.className = 'itin-field-label';
      fieldLabel.id = DateSelectorView.LABEL_ID;
      fieldLabel.htmlFor = DateSelectorView.INPUT_ID;
      fieldLabel.textContent = strings.itinerary.selectors.visitDate;

      const inputEl = document.createElement('input');
      inputEl.className = 'itin-date-input';
      inputEl.id = DateSelectorView.INPUT_ID;
      inputEl.type = 'text';
      inputEl.inputMode = 'none';
      inputEl.autocomplete = 'off';
      inputEl.readOnly = true;
      inputEl.setAttribute(OverlayModal.INITIAL_FOCUS_ATTRIBUTE, '');

      const timesMountEl = document.createElement('div');
      timesMountEl.className = 'itin-date-time-fields';

      body.append(heading, subtitle, fieldLabel, inputEl, timesMountEl);

      const actions = document.createElement('div');
      actions.className = 'itin-card-actions';

      const actionsRight = document.createElement('div');
      actionsRight.className = 'itin-actions-right';

      const nextButtonEl = DateSelectorViewHelper.createButton({
         className: 'itin-next',
         text: strings.itinerary.actions.next,
      });

      const finishButtonEl = DateSelectorViewHelper.createButton({
         className: 'itin-next itin-finish',
         text: strings.itinerary.actions.finish,
      });

      actionsRight.append(nextButtonEl, finishButtonEl);
      actions.append(actionsRight);
      card.append(topbar, body, actions);
      root.appendChild(card);

      return {
         root,
         inputEl,
         timesMountEl,
         nextButtonEl,
         finishButtonEl,
         closeButtonEl,
      };
   }
}
