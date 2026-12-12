import { ItineraryPanelFragment } from './itineraryPanelFragment.js';
import { Strings } from '../../../strings.js';

export class NoticeFragment {
   static showItineraryNoticePopup({
      title = Strings.common.headsUp,
      message = '',
      bodyContent = null,
      buttonText = Strings.itinerary.actions.ok,
      mountEl = ItineraryPanelFragment.getItineraryOverlayMountEl() ?? document.body,
      onConfirm = null,
      showCloseButton = false,
      onClose = null,
      dismissOnEscape = false,
   } = {}) {
      const existingPopup = mountEl.querySelector?.('.tzg-popup.tzg-notice')
         ?? document.querySelector('.tzg-popup.tzg-notice');
      existingPopup?.__tzgPopupCleanup?.();
      existingPopup?.remove();

      const {
         root,
         overlay,
         buttonEls,
         closeButton,
      } = ItineraryPanelFragment.createItineraryPopupLayout({
         popupClassName: 'tzg-notice',
         title,
         message,
         bodyContent,
         showCloseButton,
         actionsClassName: 'tzg-popup-actions',
         actionButtons: [
            {
               key: 'ok',
               className: 'itin-next tzg-popup-confirm',
               text: buttonText,
            },
         ],
      });

      const { close } = ItineraryPanelFragment.mountDismissablePopup({
         mountEl,
         root,
         overlay,
         initialFocusEl: buttonEls.ok,
         dismissOnOverlayClick: false,
         dismissOnEscape,
      });

      buttonEls.ok?.addEventListener('click', async () => {
         buttonEls.ok.disabled = true;

         try {
            const shouldClose = await onConfirm?.({ close });

            if (shouldClose !== false) {
               close();
            }
         }
         catch (error) {
            buttonEls.ok.disabled = false;
            throw error;
         }

         buttonEls.ok.disabled = false;
      });

      if (!closeButton) {
         return;
      }

      const handleClose = () => {
         onClose({ close });
      };

      closeButton.addEventListener('click', handleClose);
      root.addEventListener('keydown', (event) => {
         if (event.key !== 'Escape') {
            return;
         }

         event.preventDefault();
         event.stopPropagation();
         handleClose();
      });
   }
}
