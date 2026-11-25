# datefmt-demo 1.0.0

Controlled test package for PackageScope. Benign baseline (scenario S1): formats dates and does
nothing else. Never publish this package and never install it outside the PackageScope sandbox.

```js
const { format, isValid } = require("datefmt-demo");
format(new Date(Date.UTC(2026, 10, 25, 10, 30, 0)), "YYYY-MM-DD HH:mm:ss"); // "2026-11-25 10:30:00"
```
