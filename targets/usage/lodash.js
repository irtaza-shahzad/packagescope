"use strict";
const _ = require("lodash");
const assert = require("assert");
assert.deepStrictEqual(_.chunk([1, 2, 3, 4], 2), [[1, 2], [3, 4]]);
assert.deepStrictEqual(_.merge({ a: { b: 1 } }, { a: { c: 2 } }), { a: { b: 1, c: 2 } });
assert.strictEqual(_.template("hi <%= n %>")({ n: "x" }), "hi x");
process.stdout.write("lodash usage passed\n");
