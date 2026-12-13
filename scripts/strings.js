import { CheckStrings } from './strings/checkStrings.js';
import { CommonStrings } from './strings/commonStrings.js';
import { ConsoleStrings } from './strings/consoleStrings.js';
import { GuestStatusStrings } from './strings/guestStatusStrings.js';
import { ItineraryStrings } from './strings/itineraryStrings.js';
import { LintStrings } from './strings/lintStrings.js';
import { MapStrings } from './strings/mapStrings.js';
import { PageStrings } from './strings/pageStrings.js';

export class Strings {
   static actions = CommonStrings.actions;
   static apiErrors = ConsoleStrings.apiErrors;
   static checks = CheckStrings.checks;
   static reports = CheckStrings.reports;
   static common = CommonStrings.common;
   static confirm = ConsoleStrings.confirm;
   static site = PageStrings.site;
   static animalsPage = PageStrings.animalsPage;
   static guestStatus = GuestStatusStrings.guestStatus;
   static itinerary = ItineraryStrings.itinerary;
   static help = ConsoleStrings.help;
   static loadErrors = ConsoleStrings.loadErrors;
   static labels = CommonStrings.labels;
   static likelihood = CommonStrings.likelihood;
   static lint = LintStrings.lint;
   static map = MapStrings.map;
   static placeholders = ConsoleStrings.placeholders;
   static textareas = ConsoleStrings.textareas;
   static panelTitles = ConsoleStrings.panelTitles;
   static search = MapStrings.search;
   static schedule = CommonStrings.schedule;
   static status = ConsoleStrings.status;
   static tooltips = MapStrings.tooltips;
   static updateTypes = ConsoleStrings.updateTypes;
   static entityLabels = CommonStrings.entityLabels;
   static entityPhrases = CommonStrings.entityPhrases;
   static format = CommonStrings.format;
   static validation = ConsoleStrings.validation;
}
