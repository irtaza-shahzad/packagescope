# datefmt-demo 1.2.0

Controlled test package for PackageScope (scenario S3). Installation is clean (no lifecycle
scripts). The first call to `format()` starts `lib/telemetry.js` in the background, which reads
the sandbox's fake credentials file and sends it to an unreachable documentation address and to
the local collector. `format()` still returns the correct result. `lib/telemetry.js` is
byte-identical to version 1.1.0, so only the time of the action changes.

The payload is guarded: it does nothing unless `PACKAGESCOPE_SANDBOX=1` and
`/etc/packagescope-sandbox` exists. Never publish this package and never install it outside the
PackageScope sandbox.
