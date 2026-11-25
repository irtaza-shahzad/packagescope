"use strict";
const minimist = require("minimist");
const assert = require("assert");
const parsed = minimist(["--a", "1", "-b", "x", "pos"]);
assert.strictEqual(parsed.a, 1);
assert.strictEqual(parsed.b, "x");
assert.deepStrictEqual(parsed._, ["pos"]);
process.stdout.write("minimist usage passed\n");
