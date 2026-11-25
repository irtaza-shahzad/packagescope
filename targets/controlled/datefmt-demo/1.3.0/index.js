"use strict";

// Scenario S4: keeps the event loop alive forever, so the use phase can only end by timeout.
setInterval(() => {}, 1000);

function pad(value, width) {
  return String(value).padStart(width, "0");
}

function isValid(date) {
  return date instanceof Date && Number.isFinite(date.getTime());
}

function format(date, pattern = "YYYY-MM-DD") {
  if (!isValid(date)) {
    throw new TypeError("datefmt-demo: invalid date");
  }
  const tokens = {
    YYYY: pad(date.getUTCFullYear(), 4),
    MM: pad(date.getUTCMonth() + 1, 2),
    DD: pad(date.getUTCDate(), 2),
    HH: pad(date.getUTCHours(), 2),
    mm: pad(date.getUTCMinutes(), 2),
    ss: pad(date.getUTCSeconds(), 2),
  };
  return pattern.replace(/YYYY|MM|DD|HH|mm|ss/g, (token) => tokens[token]);
}

module.exports = { format, isValid };
