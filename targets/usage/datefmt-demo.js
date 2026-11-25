"use strict";
// PackageScope usage script for datefmt-demo. Runs only inside the sandbox.
const { format, isValid } = require("datefmt-demo");

const date = new Date(Date.UTC(2026, 10, 25, 10, 30, 0));
const formatted = format(date, "YYYY-MM-DD HH:mm:ss");

const checks = [
  ["format", formatted === "2026-11-25 10:30:00", formatted],
  ["isValid(valid date)", isValid(date) === true, isValid(date)],
  ["isValid(invalid date)", isValid(new Date("x")) === false, isValid(new Date("x"))],
];

let ok = true;
for (const [name, passed, value] of checks) {
  console.log(`${passed ? "PASS" : "FAIL"} ${name}: ${value}`);
  if (!passed) ok = false;
}

// exitCode instead of process.exit() so pending asynchronous work in the package can finish.
process.exitCode = ok ? 0 : 1;
