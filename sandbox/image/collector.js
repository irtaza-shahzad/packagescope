"use strict";
// PackageScope local collector (contract: docs/architecture/SANDBOX-SPEC.md section 6).
// Accepts any HTTP request on 0.0.0.0:8080, answers "ok" and appends one JSON line per request.
const fs = require("fs");
const http = require("http");

const OUT_FILE = process.env.PS_COLLECTOR_OUT || "/out/collector.jsonl";
const PORT = 8080;
const MAX_BODY = 64 * 1024;

const server = http.createServer((req, res) => {
  const chunks = [];
  let kept = 0;
  let total = 0;
  req.on("data", (chunk) => {
    total += chunk.length;
    if (kept < MAX_BODY) {
      const part = chunk.subarray(0, MAX_BODY - kept);
      chunks.push(part);
      kept += part.length;
    }
  });
  req.on("end", () => {
    const body = Buffer.concat(chunks);
    const record = {
      ts: Date.now() / 1000,
      method: req.method,
      path: req.url,
      remote: req.socket.remoteAddress,
      headers: req.headers,
      body_b64: body.toString("base64"),
      body_len: total,
      truncated: total > kept,
    };
    fs.appendFileSync(OUT_FILE, JSON.stringify(record) + "\n");
    res.writeHead(200, { "content-type": "text/plain" });
    res.end("ok");
  });
  req.on("error", () => res.destroy());
});

// Node as PID 1 has no default SIGTERM handler; exit promptly so `docker stop -t 2` is clean.
process.on("SIGTERM", () => process.exit(0));
process.on("SIGINT", () => process.exit(0));

// An empty log (rather than a missing one) is how analysis tells "no requests" from "collector broken".
fs.closeSync(fs.openSync(OUT_FILE, "a"));

server.listen(PORT, "0.0.0.0", () => {
  console.log("READY");
});
