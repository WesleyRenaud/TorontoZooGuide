import { MapClient } from '../api/mapClient.js';
import { ExploreEventView } from './exploreEventView.js';
import { ExploreUpdatesHelper } from './exploreUpdatesHelper.js';
import { ExploreUpdatesView } from './exploreUpdatesView.js';
import { ExploreUpdateView } from './exploreUpdateView.js';
import { RevealScroller } from '../shared/revealScroller.js';

export class ExploreFragment {
   static EXPLORE_TAB = {
      UPDATES: 'updates',
      EVENTS: 'events',
   };

   static createExploreUpdates({
      listEl,
   } = {}) {
      if (!listEl) {
         return null;
      }

      let updates = [];
      let events = [];
      let activeTab = ExploreFragment.EXPLORE_TAB.UPDATES;
      let currentIndex = 0;
      let isCollapsed = false;

      function getActiveItems() {
         return activeTab === ExploreFragment.EXPLORE_TAB.EVENTS ? events : updates;
      }

      function getSafeIndex(items) {
         return Math.max(0, Math.min(items.length - 1, currentIndex));
      }

      function renderCurrentItem() {
         if (!updates.length && !events.length) {
            listEl.replaceChildren();
            ExploreUpdatesView.setExploreSectionVisibility(listEl, false);
            ExploreUpdatesView.clearExploreNav(listEl);
            return;
         }

         const items = getActiveItems();

         ExploreUpdatesView.setExploreSectionVisibility(listEl, true);
         ExploreUpdatesView.syncExploreTabs({
            listEl,
            activeTab,
            updatesCount: updates.length,
            eventsCount: events.length,
         });
         currentIndex = items.length ? getSafeIndex(items) : 0;

         // Keep cards from both tabs in the grid so section height stays stable.
         listEl.replaceChildren(
            ...updates.map((update, index) => ExploreUpdateView.createUpdateCard(
               update,
               activeTab === ExploreFragment.EXPLORE_TAB.UPDATES && index === currentIndex
            )),
            ...events.map((event, index) => ExploreEventView.createEventCard(
               event,
               activeTab === ExploreFragment.EXPLORE_TAB.EVENTS && index === currentIndex
            ))
         );
         ExploreUpdatesView.renderExploreNav({
            listEl,
            itemCount: items.length,
            activeIndex: currentIndex,
            activeTab,
            onStep: step,
         });
         ExploreUpdatesView.syncExploreCollapsedState({
            listEl,
            isCollapsed,
         });
      }

      function renderItems({
         nextUpdates = updates,
         nextEvents = events,
      } = {}) {
         updates = nextUpdates;
         events = nextEvents;
         currentIndex = 0;
         activeTab = ExploreUpdatesHelper.resolveActiveTab(activeTab, updates, events);
         renderCurrentItem();
      }

      function step(delta) {
         const items = getActiveItems();

         if (items.length <= 1) {
            return;
         }

         currentIndex = (currentIndex + delta + items.length) % items.length;
         renderCurrentItem();
         RevealScroller.scrollIntoView(ExploreUpdatesView.getExploreSectionEl(listEl));
      }

      function selectTab(tab) {
         if (tab !== ExploreFragment.EXPLORE_TAB.UPDATES && tab !== ExploreFragment.EXPLORE_TAB.EVENTS) {
            return;
         }

         if (activeTab === tab) {
            return;
         }

         if (tab === ExploreFragment.EXPLORE_TAB.UPDATES && !updates.length) {
            return;
         }

         if (tab === ExploreFragment.EXPLORE_TAB.EVENTS && !events.length) {
            return;
         }

         activeTab = tab;
         currentIndex = 0;
         renderCurrentItem();
         RevealScroller.scrollIntoView(ExploreUpdatesView.getExploreSectionEl(listEl));
      }

      function toggleCollapsed() {
         isCollapsed = !isCollapsed;
         ExploreUpdatesView.syncExploreCollapsedState({
            listEl,
            isCollapsed,
         });

         if (!isCollapsed) {
            RevealScroller.scrollIntoView(ExploreUpdatesView.getExploreSectionEl(listEl));
         }
      }

      async function refresh(dateCtx) {
         const datePayload = ExploreUpdatesHelper.buildDatePayload(dateCtx);

         if (!datePayload.month || !datePayload.day) {
            renderItems({
               nextUpdates: [],
               nextEvents: [],
            });
            return;
         }

         try {
            const [nextUpdates, nextEvents] = await Promise.all([
               MapClient.getUpdates(datePayload),
               MapClient.getEvents(datePayload),
            ]);

            renderItems({
               nextUpdates,
               nextEvents,
            });
         }
         catch (err) {
            listEl.replaceChildren();
            ExploreUpdatesView.setExploreSectionVisibility(listEl, false);
            ExploreUpdatesView.clearExploreNav(listEl);
         }
      }

      function bindTab(tab, otherTab) {
         const button = ExploreUpdatesView.getExploreTabEl(listEl, tab);
         const otherButton = ExploreUpdatesView.getExploreTabEl(listEl, otherTab);
         button?.addEventListener('click', () => selectTab(tab));
         button?.addEventListener('keydown', (event) => {
            if ((event.key !== 'ArrowLeft' && event.key !== 'ArrowRight')
               || !otherButton || otherButton.disabled) {
               return;
            }

            event.preventDefault();
            selectTab(otherTab);
            otherButton.focus();
         });
      }

      renderItems({
         nextUpdates: [],
         nextEvents: [],
      });
      ExploreUpdatesView.getExploreToggleEl(listEl)?.addEventListener('click', toggleCollapsed);
      const { UPDATES, EVENTS } = ExploreFragment.EXPLORE_TAB;
      bindTab(UPDATES, EVENTS);
      bindTab(EVENTS, UPDATES);

      return { refresh };
   }
}
