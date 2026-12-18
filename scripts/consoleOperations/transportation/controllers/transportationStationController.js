import { ConsoleOperationsClient } from '../../../api/consoleOperationsClient.js';
import { ApiErrorMessageResolver } from '../../apiErrorMessageResolver.js';
import { ControllerHelper } from '../../helpers/controllerHelper.js';
import { ConsoleDropdownPopulator } from '../../options/consoleDropdownPopulator.js';
import { ConsoleOptionsLoader } from '../../options/consoleOptionsLoader.js';
import { ConsoleStatusPresenter } from '../../shell/consoleStatusPresenter.js';
import { Strings } from '../../../strings.js';

export class TransportationStationController {
   static createTransportationStationClosedController({
      showButtonEl,
      panelEl,
      cancelButtonEl,
      submitButtonEl,
      statusEl,
      transportationEl,
      transportationStationEl,
      startDateEl,
      endDateEl,
      messageEl,
      activatePanel,
   } = {}) {
      const formFieldEls = [
         transportationEl,
         transportationStationEl,
         startDateEl,
         endDateEl,
         messageEl,
      ];

      function resetStationDropdown() {
         ConsoleDropdownPopulator.populateTransportationStationDropdown(transportationStationEl, []);
      }

      function resetForm() {
         ControllerHelper.resetFormFields(formFieldEls);
         resetStationDropdown();
      }

      function getFormValues() {
         return {
            transportation: ControllerHelper.getFieldValue(transportationEl),
            transportationStation: ControllerHelper.getFieldValue(transportationStationEl),
            startDate: ControllerHelper.getFieldValue(startDateEl),
            endDate: ControllerHelper.getFieldValue(endDateEl),
            message: ControllerHelper.getFieldValue(messageEl),
         };
      }

      function validateForm({ transportation, transportationStation, startDate, endDate }) {
         if (!transportation) {
            return Strings.validation.entityRequired(Strings.entityLabels.transportation);
         }

         if (!transportationStation) {
            return Strings.validation.entityRequired(Strings.entityLabels.transportationStation);
         }

         return ControllerHelper.validateOptionalDateRange(startDate, endDate);
      }

      function show() {
         ConsoleStatusPresenter.setStatus(statusEl, '');

         if (activatePanel) {
            activatePanel(panelEl);
         }
      }

      function hide() {
         ControllerHelper.hideConsolePanel({
            panelEl,
            statusEl,
            setStatus: ConsoleStatusPresenter.setStatus,
         });
      }

      async function onShowClick() {
         await ControllerHelper.loadOptionsAndShowPanel({
            statusEl,
            setStatus: ConsoleStatusPresenter.setStatus,
            loadOptions: ConsoleOptionsLoader.loadTransportations,
            populateOptions: ConsoleDropdownPopulator.populateTransportationDropdown,
            targetEl: transportationEl,
            resetForm,
            activatePanel,
            panelEl,
            errorMessage: Strings.loadErrors.entityOptions(Strings.entityLabels.transportations),
         });
      }

      async function onTransportationChange() {
         const transportation = ControllerHelper.getFieldValue(transportationEl);

         resetStationDropdown();

         if (!transportation) {
            return;
         }

         try {
            const stations = await ConsoleOptionsLoader.loadTransportationStations(transportation);
            ConsoleDropdownPopulator.populateTransportationStationDropdown(transportationStationEl, stations);
         }
         catch (err) {
            ConsoleStatusPresenter.setStatus(
               statusEl,
               Strings.loadErrors.entityOptions(Strings.entityLabels.transportationStations),
               'is-error'
            );
         }
      }

      async function onSubmitClick() {
         const formValues = getFormValues();

         ConsoleStatusPresenter.setStatus(statusEl, '');

         const validationError = validateForm(formValues);

         if (validationError) {
            ConsoleStatusPresenter.setStatus(statusEl, validationError, 'is-error');
            return;
         }

         let startDate = null;
         let endDate = null;

         if (formValues.startDate) {
            startDate = formValues.startDate;
         }

         if (formValues.endDate) {
            endDate = formValues.endDate;
         }

         try {
            const result = await ConsoleOperationsClient.setTransportationStationClosed({
               transportation: formValues.transportation,
               transportationStation: formValues.transportationStation,
               startDate,
               endDate,
               message: formValues.message,
            });

            if (result.success) {
               ConsoleStatusPresenter.setStatus(
                  statusEl,
                  Strings.status.closed(result.transportation_station),
                  'is-success'
               );
               resetForm();
            }
            else {
               ConsoleStatusPresenter.setStatus(
                  statusEl,
                  ApiErrorMessageResolver.resolveConsoleMutationError(result),
                  'is-error'
               );
            }
         }
         catch (err) {
            ConsoleStatusPresenter.setStatus(statusEl, Strings.common.requestFailed, 'is-error');
         }
      }

      if (showButtonEl) {
         showButtonEl.addEventListener('click', onShowClick);
      }

      if (cancelButtonEl) {
         cancelButtonEl.addEventListener('click', hide);
      }

      if (transportationEl) {
         transportationEl.addEventListener('change', onTransportationChange);
      }

      if (submitButtonEl) {
         submitButtonEl.addEventListener('click', onSubmitClick);
      }

      return {
         show,
         hide,
      };
   }
}
