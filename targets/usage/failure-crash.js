"use strict";
// PackageScope failure injection (scenario S4b): the usage script crashes after loading the
// package. Runs only inside the sandbox.
require("datefmt-demo");
throw new Error("PackageScope failure injection: usage script crashed");
