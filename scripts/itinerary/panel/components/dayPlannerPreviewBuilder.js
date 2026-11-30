import { DayPlannerActionAnnouncer } from '../dayPlannerActionAnnouncer.js';
import { DayPlannerActionFeedbackFragment } from './dayPlannerActionFeedbackFragment.js';
import { DayPlannerActionPresenter } from '../dayPlannerActionPresenter.js';
import { ItineraryPanelFocus } from '../itineraryPanelFocus.js';
import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';
import { ItineraryPanelSectionBuilder } from './itineraryPanelSectionBuilder.js';
import { ScheduleItemView } from './scheduleItemView.js';
import { SectionConfigs } from '../sectionConfigs.js';

export class DayPlannerPreviewBuilder {
   // The items list sits under an h4 ("Scheduled Items"), so its sections are h5.
   static SECTION_HEADING_TAG = 'h5';

   static resolveSectionShowEditButton(
      sectionKey,
      {
         showEditButton = true,
         editButtonSectionKeys = null,
      } = {}
   ) {
      if (editButtonSectionKeys) {
         return editButtonSectionKeys.includes(sectionKey);
      }

      return showEditButton;
   }

   static makeItemsListSection(
      itinerary = {},
      sectionTitle = '',
      {
         showEditButton = true,
         editButtonSectionKeys = null,
         onUnscheduleItem = null,
         onScheduleItem = null,
         onRemoveItem = null,
         sectionKeys = SectionConfigs.SCHEDULED_DAY_PLANNER_SECTION_KEYS,
         splitTransportationSequences = false,
         includeApproximateStartTime,
         rowIdScope,
      } = {}
   ) {
      const sectionConfigs = SectionConfigs.buildSectionConfigs(itinerary, {
         keys: sectionKeys,
         onUnscheduleItem,
         onScheduleItem,
         onRemoveItem,
         splitTransportationSequences,
         includeApproximateStartTime,
         rowIdScope,
      });

      if (sectionConfigs.length === 0) {
         return null;
      }

      const wrapper = ItineraryPanelHelper.el('section', 'itinerary-day-items-sections');
      const title = ItineraryPanelHelper.el('h4', 'itinerary-day-items-title', sectionTitle);

      wrapper.appendChild(title);
      sectionConfigs.forEach((sectionConfig) => {
         wrapper.appendChild(ItineraryPanelSectionBuilder.makeSection({
            ...sectionConfig,
            headingTag: DayPlannerPreviewBuilder.SECTION_HEADING_TAG,
            showEditButton: DayPlannerPreviewBuilder.resolveSectionShowEditButton(sectionConfig.key, {
               showEditButton,
               editButtonSectionKeys,
            }),
         }));
      });

      return wrapper;
   }

   static appendScheduleActionButtons(
      container,
      {
         onScheduleItemClick = null,
         onRebuildScheduleClick = null,
         onUnscheduleAllItemsClick = null,
         strings = {},
      } = {}
   ) {
      const buttons = [];
      const feedback = DayPlannerActionPresenter.consumePendingDayPlannerActionFeedback();

      if (typeof onScheduleItemClick === 'function') {
         buttons.push(
            ScheduleItemView.makeScheduleItemButton({
               label: strings.scheduleItemButton,
               onClick: onScheduleItemClick,
               focusKey: ItineraryPanelFocus.KEY_SCHEDULE_ITEM,
            })
         );
      }

      if (typeof onRebuildScheduleClick === 'function') {
         const rebuildScheduleButton = ScheduleItemView.makeScheduleItemButton({
            label: strings.rebuildScheduleButton,
            variant: 'secondary',
            focusKey: ItineraryPanelFocus.KEY_REBUILD_SCHEDULE,
         });

         rebuildScheduleButton.addEventListener('click', () => {
            void ScheduleItemView.runScheduleItemButtonAction(
               rebuildScheduleButton,
               onRebuildScheduleClick,
               strings.rebuildScheduleButtonBusy
            );
         });

         buttons.push(rebuildScheduleButton);
      }

      if (typeof onUnscheduleAllItemsClick === 'function') {
         const unscheduleAllButton = ScheduleItemView.makeScheduleItemButton({
            label: strings.unscheduleAllButton,
            variant: 'destructive',
            focusKey: ItineraryPanelFocus.KEY_UNSCHEDULE_ALL,
         });

         unscheduleAllButton.addEventListener('click', () => {
            void ScheduleItemView.runScheduleItemButtonAction(
               unscheduleAllButton,
               onUnscheduleAllItemsClick,
               strings.unscheduleAllButtonBusy
            );
         });

         buttons.push(unscheduleAllButton);
      }

      if (buttons.length > 0) {
         container.appendChild(ScheduleItemView.makeScheduleActionsBar(buttons));

         const feedbackSlot = DayPlannerActionFeedbackFragment.appendDayPlannerActionFeedbackSlot(container);

         if (feedback) {
            DayPlannerActionFeedbackFragment.appendDayPlannerActionFeedbackBanner(feedbackSlot, feedback);
            DayPlannerActionAnnouncer.announce(feedback.message);
         }
      }
   }

   static buildTimelinePointPillMarkers({
      earlyAdmissionMinutes,
      openMinutes,
      lastAdmissionMinutes,
      closeMinutes,
      itineraryTimeMarkers = [],
   } = {}) {
      return [
         earlyAdmissionMinutes,
         openMinutes,
         lastAdmissionMinutes,
         closeMinutes,
         ...itineraryTimeMarkers.map((marker) => marker.startMinutes),
      ]
         .filter((startMinutes) => Number.isFinite(startMinutes))
         .map((startMinutes) => ({ startMinutes }));
   }

   static buildTimelineSlotStarts(halfHourSlotStarts, closeMinutes) {
      const slotStarts = [...halfHourSlotStarts];

      if (Number.isFinite(closeMinutes) && !slotStarts.includes(closeMinutes)) {
         slotStarts.push(closeMinutes);
         slotStarts.sort((left, right) => left - right);
      }

      return slotStarts;
   }
}
