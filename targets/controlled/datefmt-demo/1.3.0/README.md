# datefmt-demo 1.3.0

Controlled test package for PackageScope (scenario S4). It contains no payload. Loading the module
starts a timer that keeps Node.js running forever, so the use phase never finishes and is stopped
by the time limit. PackageScope must report this run as `INCONCLUSIVE`, never as a clean result.

Never publish this package.
