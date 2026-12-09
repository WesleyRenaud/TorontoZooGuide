import { ItineraryPanelFragment } from './itineraryPanelFragment.js';
import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';
import { Strings } from '../../../strings.js';

export class RemovedItemsPopupLayoutView {
   static createRemovedItemsPopupLayout({ isEmptyItinerary = false } = {}) {
      const content = ItineraryPanelHelper.el(
         'div',
         isEmptyItinerary
            ? 'itin-removed-popup-content itin-removed-popup-content-empty'
            : 'itin-removed-popup-content'
      );

      content.appendChild(
         ItineraryPanelHelper.el(
            'h2',
            'itin-h1',
            isEmptyItinerary
               ? Strings.itinerary.removedItems.emptyItineraryTitle
               : Strings.itinerary.removedItems.someDetailsChanged
         )
      );

      content.appendChild(
         ItineraryPanelHelper.el(
            'div',
            'itin-subtitle',
            isEmptyItinerary
               ? Strings.itinerary.removedItems.emptyItinerarySubtitle
               : Strings.itinerary.removedItems.changedSubtitle
         )
      );

      const {
         root,
         overlay,
         buttonEls,
         closeButton,
      } = ItineraryPanelFragment.createItineraryPopupLayout({
         cardClassName: 'itin-removed-popup-card',
         bodyClassName: 'itin-removed-popup-body',
         title: Strings.itinerary.removedItems.itineraryUpdated,
         bodyContent: content,
         showCloseButton: true,
         closeAriaLabel: Strings.common.close,
         actionButtons: [
            {
               key: 'ok',
               className: 'itin-finish',
               text: Strings.itinerary.actions.accept,
            },
         ],
      });

      return {
         root,
         overlay,
         content,
         closeBtn: closeButton,
         okBtn: buttonEls.ok,
      };
   }
}
