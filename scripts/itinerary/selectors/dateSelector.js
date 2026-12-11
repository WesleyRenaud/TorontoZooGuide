import { DateSelectionModel } from './dateSelectionModel.js';
import { DateSelectorPickerBinder } from './dateSelectorPickerBinder.js';
import { DateSelectorTimeFields } from './dateSelectorTimeFields.js';
import { DateSelectorView } from './dateSelectorView.js';
import { ItineraryService } from '../itineraryService.js';
import { ItineraryTimeView } from '../panel/components/itineraryTimeView.js';
import { Strings } from '../../strings.js';
import { VisitDateFormatter } from '../../visitDates/visitDateFormatter.js';
import { VisitDateValidator } from '../../visitDates/visitDateValidator.js';

export class DateSelector {
   static createItineraryDateSelectorController({
   mountEl,
   initialArrivalTime = null,
   initialDepartureTime = null,
   earliestSelectableDate = null,
   hideNextButton = false,
   titleText = null,
   subtitleText = null,
   itinerary = {},
   onSave,
   onFinish,
   onClose,
   deps = {},
} = {}) {
      const {
         buildView = DateSelectorView.buildDateSelectorView,
         createPicker = DateSelectorPickerBinder.createDatePickerBinding,
         getTodayFn = VisitDateValidator.getToday,
         getZooHoursFn = ItineraryService.getZooHours,
         makeTimeInput = ItineraryTimeView.makeItineraryTimeInput,
      } = deps;

      let elements = null;
      let picker = null;
      let arrivalTime = initialArrivalTime;
      let departureTime = initialDepartureTime;
      let zooHours = null;
      let timeFieldsPromise = Promise.resolve();
      let visitTimesBubble = null;

      const earliestFloor = earliestSelectableDate ?? getTodayFn();

      function syncInputValue(date = model.getDate()) {
         if (!elements?.inputEl || !date) {
            return;
         }

         elements.inputEl.value = VisitDateFormatter.formatLong(date);
      }

      function mountTimeFields() {
         DateSelectorTimeFields.mount({
            containerEl: elements?.timesMountEl,
            arrivalTime,
            departureTime,
            zooHours,
            itinerary,
            strings: Strings,
            makeTimeInput,
            onArrivalTimeChange: (nextArrivalTime) => {
               arrivalTime = nextArrivalTime;
            },
            onDepartureTimeChange: (nextDepartureTime) => {
               departureTime = nextDepartureTime;
            },
            getArrivalTime: () => arrivalTime,
            getDepartureTime: () => departureTime,
         });
      }

      async function refreshTimeFields(date) {
         if (!elements?.timesMountEl) {
            return;
         }

         const nextZooHours = await getZooHoursFn(VisitDateValidator.toISODate(date));

         if (date.getTime() !== model.getDate().getTime()) {
            return;
         }

         zooHours = nextZooHours;
         mountTimeFields();
      }

      const model = DateSelectionModel.createDateSelectionModel({
         syncInputValue,
         onDateChanged: (date) => {
            timeFieldsPromise = refreshTimeFields(date);
         },
         earliestDateFloor: earliestFloor,
         getTodayFn,
      });

      function dismissVisitTimesBubble() {
         if (!visitTimesBubble) {
            return;
         }

         visitTimesBubble.dismiss();
         visitTimesBubble = null;
      }

      function commitDateSelection(callback) {
         const saved = model.persistCurrentDate();

         if (!saved) {
            return;
         }

         dismissVisitTimesBubble();

         const visitTimesIssue = DateSelectorTimeFields.resolveVisitTimesValidationIssue(
            arrivalTime,
            departureTime,
            zooHours,
            itinerary
         );

         if (visitTimesIssue) {
            visitTimesBubble = DateSelectorTimeFields.showVisitTimesValidationIssue(
               elements.timesMountEl,
               visitTimesIssue
            );
            return;
         }

         picker?.close();
         callback?.(saved.date, saved.dateObj);
      }

      function bindDomEvents() {
         elements?.nextButtonEl?.addEventListener('click', () => {
            commitDateSelection(onSave);
         });

         elements?.finishButtonEl?.addEventListener('click', () => {
            commitDateSelection(onFinish);
         });

         elements?.closeButtonEl?.addEventListener('click', () => {
            picker?.close();
            onClose?.();
         });
      }

      function ensureView() {
         if (elements) {
            return;
         }

         elements = buildView(Strings);

         if (titleText && elements.root) {
            elements.root.querySelector('.itin-h1').textContent = titleText;
         }

         if (subtitleText && elements.root) {
            elements.root.querySelector('.itin-subtitle').textContent = subtitleText;
         }

         bindDomEvents();
         picker = createPicker({
            inputEl: elements.inputEl,
            getDate: model.getDate,
            setDate: model.setDate,
            syncInputValue,
            earliestDateFloor: earliestFloor,
            getTodayFn,
         });
         picker.init();
      }

      async function show() {
         if (!mountEl) {
            return;
         }

         ensureView();
         model.setDate(model.getDisplayDate(), { updateInput: false, persist: false });
         syncInputValue();

         if (picker) {
            picker.syncBounds();
         }

         if (elements.nextButtonEl) {
            elements.nextButtonEl.hidden = hideNextButton;
         }

         mountEl.replaceChildren(elements.root);
         await timeFieldsPromise;
      }

      function hide() {
         dismissVisitTimesBubble();
         picker?.close();

         if (!mountEl) {
            return;
         }

         mountEl.replaceChildren();
      }

      return {
         show,
         hide,
         getDate: model.getDate,
         setDate: model.setDate,
         getArrivalTime: () => arrivalTime,
         getDepartureTime: () => departureTime,
      };
   }
}
