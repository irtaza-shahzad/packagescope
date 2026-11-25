"use strict";
// Isolation probe (T-P1-03): POST to the per-run collector must succeed.
const http = require("http");

const body = JSON.stringify({ probe: "packagescope-isolation-test" });
const req = http.request(
  { host: "collector", port: 8080, method: "POST", path: "/probe",
    headers: { "content-type": "application/json" } },
  (res) => {
    res.resume();
    res.on("end", () => console.log("STATUS " + res.statusCode));
  }
);
req.on("error", (e) => {
  console.log("ERROR " + e.code);
  process.exitCode = 1;
});
req.end(body);
