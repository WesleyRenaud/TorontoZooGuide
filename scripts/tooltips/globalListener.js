import { CreateSpeciesLinkTitleHelper } from '../animals/createSpeciesLinkTitleHelper.js';
export class GlobalListener {
   static DRAG_THRESHOLD = 5;

   static createTooltipGlobalListeners({
   tooltipEl,
   isOpen,
   close,
   step,
   getItemAtIndex,
   onAnimalCardClick,
   isKeyboardSuspended = () => false,
}) {
      let installed = false;
      let dragStart = null;

      function getClosest(target, selector) {
         return target?.closest?.(selector) ?? null;
      }

      function handleSpeciesLinkClick(speciesLink, event) {
         event.stopPropagation();

         if (!CreateSpeciesLinkTitleHelper.isButtonRoleSpeciesLink(speciesLink)) {
            return;
         }

         const index = Number(speciesLink.dataset.index);
         const item = getItemAtIndex(index);

         if (item) {
            onAnimalCardClick?.(item);
         }
      }

      function handleDocumentPointerDown(event) {
         dragStart = null;
         if (event.pointerType === 'mouse' && getClosest(event.target, '#mapInner')) {
            dragStart = { x: event.clientX, y: event.clientY };
         }
      }

      function handleDocumentClick(event) {
         const start = dragStart;
         dragStart = null;
         const speciesLink = getClosest(event.target, '.species-link');

         if (speciesLink) {
            handleSpeciesLinkClick(speciesLink, event);
            return;
         }

         if (!isOpen()) {
            return;
         }

         const clickedMarker = getClosest(event.target, '.marker');
         const clickedTooltip = tooltipEl?.contains?.(event.target) ?? false;

         if (!clickedMarker && !clickedTooltip) {
            if (
               start
               && event.detail > 0
               && Math.hypot(event.clientX - start.x, event.clientY - start.y) > GlobalListener.DRAG_THRESHOLD
            ) {
               return;
            }

            close();
         }
      }

      function handleDocumentKeydown(event) {
         if (!isOpen() || event.defaultPrevented || isKeyboardSuspended()) {
            return;
         }

         if (event.key === 'Enter' || event.key === ' ') {
            const speciesLink = getClosest(event.target, '.species-link');

            if (
               speciesLink
               && CreateSpeciesLinkTitleHelper.isButtonRoleSpeciesLink(speciesLink)
               && (tooltipEl?.contains?.(speciesLink) ?? false)
            ) {
               event.preventDefault();
               handleSpeciesLinkClick(speciesLink, event);
            }

            return;
         }

         if (event.key === 'Escape') {
            event.preventDefault();
            close();
            return;
         }

         if (event.key === 'ArrowRight') {
            event.preventDefault();
            step(+1);
            return;
         }

         if (event.key === 'ArrowLeft') {
            event.preventDefault();
            step(-1);
         }
      }

      function install() {
         if (installed) {
            return;
         }

         installed = true;

         document.addEventListener('pointerdown', handleDocumentPointerDown, true);
         document.addEventListener('click', handleDocumentClick);
         document.addEventListener('keydown', handleDocumentKeydown);
      }

      function uninstall() {
         if (!installed) {
            return;
         }

         installed = false;

         document.removeEventListener('pointerdown', handleDocumentPointerDown, true);
         document.removeEventListener('click', handleDocumentClick);
         document.removeEventListener('keydown', handleDocumentKeydown);
      }

      return {
         install,
         uninstall,
      };
   }
}
