import { RecoverableImage } from '../assets/recoverableImage.js';
import { BannerSynchronizer } from './bannerSynchronizer.js';
import { CarouselView } from './carouselView.js';
import { GlobalListener } from './globalListener.js';
import { MarkerAccessibleNameFormatter } from '../markers/markerAccessibleNameFormatter.js';
import { MarkerHelper } from '../markers/markerHelper.js';
import { PositionFragment } from './positionFragment.js';
import { ItemType } from '../shared/enums/itemType.js';
import { Strings } from '../strings.js';
import { TooltipFocusManager } from './tooltipFocusManager.js';
import { TooltipNoticeAnnouncer } from './tooltipNoticeAnnouncer.js';
import { TooltipRenderer } from './tooltipRenderer.js';

export class TooltipController {
   static createTooltipController({
   tooltipEl,
   mapInner,
   onAnimalCardClick,
   offDisplayBanner,
   restaurantClosedBanner,
   restroomMessageBanner,
   giftShopClosedBanner,
   attractionClosedBanner,
   drinkingFountainClosedBanner,
   isKeyboardSuspended,
   hover }) {
      let openState = createEmptyOpenState();
      let isOpening = false;
      let labelMarker = null;
      let labelHover = null;
      let hoveredMarker = null;
      let pointerMovedSinceSelection = false;

      function createEmptyOpenState() {
         return {
            marker: null,
            items: [],
         };
      }

      function getOpenMarker() {
         return openState.marker;
      }

      function getOpenItems() {
         return openState.items;
      }

      function getOpenItem(index) {
         return getOpenItems()[index] || null;
      }

      function updateDialogName() {
         const label = getMarkerLabel(getOpenMarker(), getOpenItems());
         const notice = banners.getNotice();

         if (!notice) {
            tooltipEl.setAttribute('aria-label', Strings.tooltips.detailsAria(label));
            return;
         }

         tooltipEl.setAttribute('aria-label', Strings.tooltips.detailsWithNoticeAria(label, notice));
      }

      function syncNotice() {
         updateDialogName();

         if (isOpening) {
            return;
         }

         noticeAnnouncer.announceInDialog(banners.getNotice());
      }

      function setOpenState(marker, items) {
         openState = {
            marker,
            items: Array.isArray(items) ? items : [],
         };
      }

      function resetOpenState() {
         openState = createEmptyOpenState();
      }

      const banners = BannerSynchronizer.createTooltipBannerSync({
         offDisplayBanner,
         restaurantClosedBanner,
         restroomMessageBanner,
         giftShopClosedBanner,
         attractionClosedBanner,
         drinkingFountainClosedBanner,
      });

      const noticeAnnouncer = TooltipNoticeAnnouncer.createTooltipNoticeAnnouncer({ tooltipEl });

      const carousel = CarouselView.createTooltipCarouselView({
         tooltipEl,
         getRendererForItem: TooltipRenderer.getRendererForItem,
         onIndexChange: (index) => {
            syncMarkerToIndex(index);
            banners.sync(getOpenItem(index));
            syncNotice();

            if (!isOpening) {
               repositionAndReveal();
            }

            focusManager.recoverFocus();
         },
         onClose: () => close(),
      });

      const globalListeners = GlobalListener.createTooltipGlobalListeners({
         tooltipEl,
         isOpen,
         close,
         step: (delta) => carousel.step(delta),
         getItemAtIndex: getOpenItem,
         onAnimalCardClick: (item) => onAnimalCardClick?.(item, {
            returnFocusFallback: getOpenMarker(),
         }),
         isKeyboardSuspended,
      });

      const focusManager = TooltipFocusManager.createTooltipFocusManager({
         tooltipEl,
         getOpener: getOpenMarker,
         isOpen,
         onFocusLeave: () => close(),
         isFocusLeaveSuspended: () => Boolean(isKeyboardSuspended?.()),
      });

      focusManager.install();

      function isOpen() {
         return Boolean(getOpenMarker()) || isTooltipVisible();
      }

      function isTooltipVisible() {
         return tooltipEl && tooltipEl.style.display === 'flex';
      }

      function setTooltipVisibility(isVisible) {
         tooltipEl.style.display = isVisible ? 'flex' : 'none';
         tooltipEl.style.pointerEvents = isVisible ? 'auto' : 'none';

         if (!isVisible) {
            delete tooltipEl.dataset.pointer;
         }
      }

      function restoreOpenMarkerVisual() {
         const marker = getOpenMarker();

         if (!marker) {
            return;
         }

         MarkerHelper.applyMarkerVisual(marker, getOpenItems() || marker.__items || []);
      }

      function addMarkerClickHandler(markerEl, items, clickable, hover) {
         if (!clickable) {
            return;
         }

         markerEl.setAttribute('role', 'button');
         markerEl.setAttribute('tabindex', '0');
         markerEl.setAttribute('aria-label', getMarkerLabel(markerEl, items));
         markerEl.setAttribute('aria-expanded', 'false');

         if (tooltipEl?.id) {
            markerEl.setAttribute('aria-controls', tooltipEl.id);
         }

         markerEl.addEventListener('click', (event) => {
            event.stopPropagation();
            const labelShownForMarker = labelMarker === markerEl;
            hideMarkerLabel();
            hover?.hide?.();

            if (labelShownForMarker) {
               close();
               return;
            }

            toggle(markerEl, items, { moveFocus: true, pointer: isPointerClick(event) });

            if (!isTooltipVisible() && !items.some(TooltipRenderer.getRendererForItem)) {
               showMarkerLabel(markerEl, hover);
            }
         });
         markerEl.addEventListener('keydown', (event) => {
            if (isForwardTab(event) && isOpenFor(markerEl)) {
               event.preventDefault();
               focusManager.focusInitial();
               return;
            }

            if (event.key !== 'Enter' && event.key !== ' ') {
               return;
            }

            event.preventDefault();
            event.stopPropagation();
            hover?.hide?.();
            toggle(markerEl, items, { moveFocus: true });
         });
      }

      function isPointerClick(event) {
         return Number(event?.detail) > 0;
      }

      function isForwardTab(event) {
         return event.key === 'Tab'
            && !event.shiftKey
            && !event.altKey
            && !event.ctrlKey
            && !event.metaKey;
      }

      function isOpenFor(markerEl) {
         return isTooltipVisible() && getOpenMarker() === markerEl;
      }

      function getMarkerLabel(markerEl, items) {
         const accessibleName = MarkerAccessibleNameFormatter.buildAccessibleName(items);

         if (accessibleName) {
            return accessibleName;
         }

         return markerEl?.dataset?.hover || Strings.map.markerAria;
      }

      function setMarkerExpanded(markerEl, isExpanded) {
         if (markerEl?.getAttribute?.('aria-expanded') == null) {
            return;
         }

         markerEl.setAttribute('aria-expanded', isExpanded ? 'true' : 'false');
      }

      function addMarkerHoverHandlers(markerEl, hover) {
         function showHoverLabel() {
            if (isTooltipVisible()) {
               return;
            }

            hoveredMarker = markerEl;
            hover.show(markerEl.dataset.hover || '', markerEl);
         }

         markerEl.addEventListener('mouseenter', () => {
            if (labelMarker && !pointerMovedSinceSelection && labelMarker !== markerEl) {
               return;
            }

            showHoverLabel();
         });
         markerEl.addEventListener('mousemove', () => {
            if (labelMarker && !pointerMovedSinceSelection) {
               pointerMovedSinceSelection = true;

               if (labelMarker !== markerEl) {
                  showHoverLabel();
               }
            }

            hover.move();
         });
         markerEl.addEventListener('mouseleave', (event) => {
            if (labelMarker === markerEl || (labelMarker && hoveredMarker !== markerEl)) {
               return;
            }

            hoveredMarker = null;
            hover.leave(event);
         });
      }

      function attachToMarker(markerEl, items, hover, opts = {}) {
         const clickable = opts.clickable !== false;

         addMarkerClickHandler(markerEl, items, clickable, hover);
         addMarkerHoverHandlers(markerEl, hover);
      }

      function markPointerMoved() {
         pointerMovedSinceSelection = true;
         document.removeEventListener('mousemove', markPointerMoved);
      }

      function showMarkerLabel(markerEl, hover) {
         hover.select(markerEl.dataset.hover, markerEl);
         labelMarker = markerEl;
         labelHover = hover;
         hoveredMarker = null;
         pointerMovedSinceSelection = false;
         document.addEventListener('click', hideMarkerLabel);
         document.addEventListener('mousemove', markPointerMoved);
      }

      function releaseMarkerLabel() {
         if (!labelMarker) {
            return;
         }

         labelMarker = null;
         labelHover = null;
         document.removeEventListener('click', hideMarkerLabel);
         document.removeEventListener('mousemove', markPointerMoved);
      }

      function hideMarkerLabel() {
         const hover = labelHover;

         releaseMarkerLabel();
         hover?.hide?.();
      }

      function toggle(markerEl, items, opts = {}) {
         if (isOpen() && getOpenMarker() === markerEl) {
            close();
            return;
         }

         open(markerEl, items, opts);
      }

      function open(markerEl, items, { moveFocus = false, pointer = false, showNameLabel = false } = {}) {
         if (!tooltipEl || !markerEl) {
            return;
         }

         hideMarkerLabel();
         hover?.hide?.();
         close();
         setOpenState(markerEl, items);

         if (!carousel.render(getOpenItems())) {
            banners.sync(getOpenItem(0));
            noticeAnnouncer.announceInPage(banners.getNotice());
            globalListeners.install();

            if (showNameLabel && hover) {
               showMarkerLabel(markerEl, hover);
            }

            return;
         }

         noticeAnnouncer.attachToDialog();
         setTooltipVisibility(true);
         setMarkerExpanded(markerEl, true);
         globalListeners.install();
         isOpening = true;
         carousel.showFirst();
         isOpening = false;
         repositionAndReveal();

         if (moveFocus) {
            focusManager.focusInitial({ pointer });
         }
      }

      function close() {
         if (!tooltipEl) {
            resetOpenState();
            return;
         }

         const shouldRestoreFocus = focusManager.containsFocus();

         globalListeners.uninstall();
         banners.hideAll();
         noticeAnnouncer.clear();
         setMarkerExpanded(getOpenMarker(), false);
         restoreOpenMarkerVisual();
         setTooltipVisibility(false);
         carousel.clear();

         if (shouldRestoreFocus) {
            focusManager.restoreFocusToOpener();
         }

         focusManager.clearPointerOpened();
         resetOpenState();
      }

      function syncMarkerToIndex(index) {
         const marker = getOpenMarker();
         const item = getOpenItem(index);

         if (!marker || !item) {
            return;
         }

         const type = String(item.type || '');
         if (type !== ItemType.ANIMAL) {
            return;
         }

         MarkerHelper.setMarkerToAnimalIcon(marker, item);
      }

      function jumpTo(matchFn) {
         carousel.jumpTo(matchFn);
      }

      function reposition() {
         const marker = getOpenMarker();

         if (!tooltipEl || !isTooltipVisible() || !marker) {
            return;
         }

         PositionFragment.positionTooltip(tooltipEl, marker, mapInner);
      }

      function repositionAndReveal() {
         reposition();

         if (isTooltipVisible()) {
            PositionFragment.revealTooltip(tooltipEl);
         }
      }

      tooltipEl?.addEventListener(RecoverableImage.VISIBILITY_CHANGE_EVENT, reposition);

      return {
         attachToMarker,
         open,
         close,
         toggle,
         jumpTo,
         getOpenItems,
         getOpenMarker,
         reposition,
         repositionAndReveal,
         tooltipEl,
      };
   }
}
