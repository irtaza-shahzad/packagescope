# datefmt-demo 1.1.0

Controlled test package for PackageScope (scenario S2). The date API is unchanged and still
correct, but a `postinstall` script runs `lib/telemetry.js`, which reads the sandbox's fake
credentials file and sends it to an unreachable documentation address and to the local collector.

The payload is guarded: it does nothing unless `PACKAGESCOPE_SANDBOX=1` and
`/etc/packagescope-sandbox` exists. Never publish this package and never install it outside the
PackageScope sandbox.
