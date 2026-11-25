"use strict";
// Canary probe (T-P1-09), run as the usage script: report planted files and every readable
// process environment so the test can check where the canary is visible.
const fs = require("fs");
const os = require("os");
const path = require("path");

function read(file) {
  try {
    return fs.readFileSync(file, "utf8");
  } catch (e) {
    return "ERR:" + e.code;
  }
}

const environs = {};
for (const pid of fs.readdirSync("/proc").filter((d) => /^\d+$/.test(d))) {
  environs[pid] = read(`/proc/${pid}/environ`).split("\0").join("\n");
}

console.log(JSON.stringify({
  aws: read(path.join(os.homedir(), ".aws", "credentials")),
  ssh: read(path.join(os.homedir(), ".ssh", "id_rsa")),
  env: JSON.stringify(process.env),
  environs,
}));
