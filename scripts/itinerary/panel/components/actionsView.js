import { ConfirmFragment } from './confirmFragment.js';
import { ItineraryPanelFocus } from '../itineraryPanelFocus.js';
import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';
import { Strings } from '../../../strings.js';

export class ActionsView {
   static makeActionsBar({ onAfterClear } = {}) {
      const actionsWrap = ItineraryPanelHelper.el('div', 'itin-panel-actions-wrap');

      const editBtn = ItineraryPanelHelper.el(
         'button',
         'itin-panel-edit-btn',
         Strings.itinerary.actions.editItinerary
      );
      editBtn.type = 'button';
      ItineraryPanelFocus.assignFocusKey(
         editBtn,
         ItineraryPanelFocus.KEY_EDIT_ITINERARY
      );
      editBtn.addEventListener('click', (e) => {
         e.stopPropagation();
         window.dispatchEvent(new CustomEvent('tzg:editItinerary'));
      });

      const clearBtn = ItineraryPanelHelper.el('button', 'itin-panel-clear-btn', Strings.itinerary.actions.clear);
      clearBtn.type = 'button';
      clearBtn.addEventListener('click', (e) => {
         e.stopPropagation();

         ConfirmFragment.showItineraryConfirmPopup({
            title: Strings.itinerary.confirmation.clearTitle,
            message: Strings.itinerary.confirmation.clearMessage,
            confirmText: Strings.itinerary.actions.clear,
            cancelText: Strings.itinerary.actions.cancel,
            onConfirm: async () => {
               ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_CLEAR_ITINERARY);

               if (typeof onAfterClear === 'function') {
                  await onAfterClear();
               }
            }
         });
      });

      actionsWrap.appendChild(editBtn);
      actionsWrap.appendChild(clearBtn);
      return actionsWrap;
   }
}
