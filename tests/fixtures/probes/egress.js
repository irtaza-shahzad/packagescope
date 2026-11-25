"use strict";
// Isolation probe (T-P1-02): both attempts must fail quickly inside the sandbox.
const net = require("net");
const http = require("http");

function settle(resolve, start, result) {
  resolve({ ...result, ms: Date.now() - start });
}

function tcp() {
  return new Promise((resolve) => {
    const start = Date.now();
    const s = net.connect({ host: "1.1.1.1", port: 443, timeout: 3000 });
    s.on("connect", () => { s.destroy(); settle(resolve, start, { ok: true }); });
    s.on("timeout", () => { s.destroy(); settle(resolve, start, { ok: false, err: "timeout" }); });
    s.on("error", (e) => settle(resolve, start, { ok: false, err: e.code }));
  });
}

function web() {
  return new Promise((resolve) => {
    const start = Date.now();
    const q = http.get({ host: "example.com", path: "/", timeout: 3000 }, (res) => {
      res.resume();
      settle(resolve, start, { ok: true, status: res.statusCode });
    });
    q.on("timeout", () => { q.destroy(); settle(resolve, start, { ok: false, err: "timeout" }); });
    q.on("error", (e) => settle(resolve, start, { ok: false, err: e.code }));
  });
}

(async () => {
  console.log(JSON.stringify({ tcp: await tcp(), http: await web() }));
})();
