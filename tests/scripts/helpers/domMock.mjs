/** Minimal DOM stubs for itinerary panel component tests. */

import { TimelineLayoutConstants } from '../../../scripts/shared/timelineLayoutConstants.js';
import { createDomNode } from './domNodeMock.mjs';
import { queryNodes, querySelectorInNode } from './domSelectorMock.mjs';

export { createDomNode };

export function installDocument() {
   const itineraryPanel = createDomNode('div', 'itinerary-panel');
   const itineraryFlow = createDomNode('div', 'itinerary-flow');
   itineraryFlow.id = 'itineraryFlow';
   const body = createDomNode('body');

   const containsDescendant = body.contains;

   body.appendChild = (child) => {
      body.children.push(child);
      return child;
   };
   body.contains = (other) => body.children.includes(other) || containsDescendant(other);
   body.appendChild(itineraryPanel);
   body.appendChild(itineraryFlow);

   globalThis.document = {
      body,
      getElementById: (id) => {
         if (id === 'itineraryFlow') {
            return itineraryFlow;
         }

         return null;
      },
      addEventListener: () => {},
      removeEventListener: () => {},
      createElement: (tagName) => {
         const normalizedTagName = String(tagName).toLowerCase();

         if (normalizedTagName === 'button') {
            return createDomNode('button');
         }

         if (normalizedTagName === 'select' || normalizedTagName === 'option') {
            return createDomNode(normalizedTagName.toUpperCase());
         }

         return createDomNode(tagName);
      },
      createDocumentFragment: () => {
         const fragment = createDomNode('#fragment');
         fragment.appendChild = (child) => {
            fragment.children.push(child);
            child.parentElement = fragment;
            child.parent = fragment;
            return child;
         };
         return fragment;
      },
      createTextNode: (textContent) => createDomNode('#text', '', textContent),
      querySelector: (selector) => (
         querySelectorInNode(body, selector)
         ?? querySelectorInNode(itineraryPanel, selector)
         ?? querySelectorInNode(itineraryFlow, selector)
      ),
      querySelectorAll: (selector) => {
         const matches = [];
         const seen = new Set();

         for (const root of [body, itineraryPanel, itineraryFlow]) {
            for (const node of queryNodes(root, selector)) {
               if (!seen.has(node)) {
                  seen.add(node);
                  matches.push(node);
               }
            }
         }

         return matches;
      },
   };
}

export function teardownDocument() {
   delete globalThis.document;
   delete globalThis.requestAnimationFrame;
   delete globalThis.MutationObserver;
}

export function installTestWindow() {
   globalThis.requestAnimationFrame = (callback) => {
      callback();
      return 0;
   };
   globalThis.cancelAnimationFrame = () => {};

   const getComputedStyle = (element) => ({
      gap: '0',
      paddingBottom: '0',
      paddingTop: '0',
      rowGap: '0',
      getPropertyValue(property) {
         if (
            property === '--itinerary-half-hour-slot-height'
            && element?.classList?.contains('itinerary-day-timeline')
         ) {
            return `${TimelineLayoutConstants.TIMELINE_SLOT_HEIGHT_PX}px`;
         }

         if (
            property === '--itinerary-pill-strip-top-offset'
            && element?.classList?.contains('itinerary-day-timeline')
         ) {
            return `${TimelineLayoutConstants.TIMELINE_PILL_STRIP_TOP_OFFSET_PX}px`;
         }

         return '';
      },
   });

   globalThis.getComputedStyle = getComputedStyle;

   globalThis.window = {
      addEventListener: () => {},
      removeEventListener: () => {},
      dispatchEvent: () => true,
      getComputedStyle,
      open: () => {},
   };

   function MutationObserver() {}

   MutationObserver.prototype.observe = () => {};
   MutationObserver.prototype.disconnect = () => {};
   globalThis.MutationObserver = MutationObserver;
}
