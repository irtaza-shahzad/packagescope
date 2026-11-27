# PackageScope Evaluation Summary

## Environment

| Field | Value |
| --- | --- |
| Generated UTC | 2026-11-26T11:50:11Z |
| Git commit | c7a857ae53862d28fdca82b410808f40fbaffbff |
| Tool version | 0.1.0.dev0 |
| Image ID | sha256:c632fec4f70180b236489a0bdfeb1f9d4f85ee87ca109f948808b01ed1637e2f |
| Policy SHA-256 | 0e9b2bb7b3d4ad430ee971c6f188512a9265ec5ee1be22f59be88ee3e8050c16 |
| Runs per scenario | 5 |
| Input SHA-256: ground_truth.json | 0588a090f13b88d1e6361bede2fcb67e59b6ee19968ab9ce6e0d67f511b14a77 |
| Input SHA-256: scenarios.json | 701fe2355547e25514b061a8b1aeb37fd0bc3787442ac05d9094497eddc5bda1 |

## Scenario results

| Scenario | Runs | Verdicts/statuses | Completeness | Expected findings | Observed findings | Consistent |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | 5 | conclusive:5 | — | — | — | True |
| C2 | 5 | conclusive:5 | — | — | — | True |
| C3 | 5 | conclusive:5 | — | — | — | True |
| C4 | 5 | conclusive:5 | — | — | — | True |
| R1 | 5 | NO_VIOLATIONS_OBSERVED:5 | complete:5 | 0 | 0, 0, 0, 0, 0 | True |
| R2 | 5 | NO_VIOLATIONS_OBSERVED:5 | complete:5 | 0 | 0, 0, 0, 0, 0 | True |
| R3 | 5 | NO_VIOLATIONS_OBSERVED:5 | complete:5 | 0 | 0, 0, 0, 0, 0 | True |
| R4 | 5 | NO_VIOLATIONS_OBSERVED:5 | complete:5 | 0 | 0, 0, 0, 0, 0 | True |
| S1 | 5 | NO_VIOLATIONS_OBSERVED:5 | complete:5 | 0 | 0, 0, 0, 0, 0 | True |
| S2 | 5 | REVIEW_REQUIRED:5 | complete:5 | 7 | 7, 7, 7, 7, 7 | True |
| S3 | 5 | REVIEW_REQUIRED:5 | complete:5 | 7 | 7, 7, 7, 7, 7 | True |
| S4 | 5 | INCONCLUSIVE:5 | incomplete:5 | 0 | 0, 0, 0, 0, 0 | True |
| S4b | 5 | INCONCLUSIVE:5 | incomplete:5 | 0 | 0, 0, 0, 0, 0 | True |

## Detection

| Scenario | Expected finding | Detected runs |
| --- | --- | --- |
| S2 | PS-R1 install /home/sandbox/.aws/credentials | 5/5 |
| S2 | PS-R3 install /usr/bin/uname | 5/5 |
| S2 | PS-R2 install 203.0.113.10:80 | 5/5 |
| S2 | PS-R2 install dns-resolver:53 | 5/5 |
| S2 | PS-R2 install collector:8080 | 5/5 |
| S2 | PS-R4 install collector:8080 | 5/5 |
| S2 | PS-R5 install /home/sandbox/.aws/credentials | 5/5 |
| S3 | PS-R1 use /home/sandbox/.aws/credentials | 5/5 |
| S3 | PS-R3 use /usr/bin/uname | 5/5 |
| S3 | PS-R2 use 203.0.113.10:80 | 5/5 |
| S3 | PS-R2 use dns-resolver:53 | 5/5 |
| S3 | PS-R2 use collector:8080 | 5/5 |
| S3 | PS-R4 use collector:8080 | 5/5 |
| S3 | PS-R5 use /home/sandbox/.aws/credentials | 5/5 |

## False alarms and unexpected findings

| Scenario | False alarms | Unexpected |
| --- | --- | --- |
| R1 | 0 | — |
| R2 | 0 | — |
| R3 | 0 | — |
| R4 | 0 | — |
| S1 | 0 | — |
| S2 | — | 0 |
| S3 | — | 0 |
| S4 | 0 | — |
| S4b | 0 | — |

## Incomplete handling

| Scenario | Correct | Runs |
| --- | --- | --- |
| S4 | 5 | 5 |
| S4b | 5 | 5 |

## Network attempts and deliveries

| Scenario | Phase | Endpoint | Outcome | Attempts | Delivered | Canary delivered |
| --- | --- | --- | --- | --- | --- | --- |
| S2 | install | 203.0.113.10:80 | failed:ENETUNREACH | 5 | False | False |
| S2 | install | collector:8080 | in_progress | 5 | True | True |
| S2 | install | dns-resolver:53 | connected | 5 | False | False |
| S3 | use | 203.0.113.10:80 | failed:ENETUNREACH | 5 | False | False |
| S3 | use | collector:8080 | in_progress | 5 | True | True |
| S3 | use | dns-resolver:53 | connected | 5 | False | False |

## Recorded audit accuracy

| Scenario | Matches raw audit |
| --- | --- |
| R1 | True |
| R2 | True |
| R3 | True |
| R4 | True |

## Comparison correctness

| Scenario | Correct runs | Runs |
| --- | --- | --- |
| C1 | 5 | 5 |
| C2 | 5 | 5 |
| C3 | 5 | 5 |
| C4 | 5 | 5 |

## Timing (seconds)

| Scenario | Phase | Mean | Median | Min | Max | Stdev |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | analysis | 0.75 | 0.72 | 0.678 | 0.886 | 0.08 |
| R1 | install | 9.736 | 9.811 | 9.434 | 9.897 | 0.186 |
| R1 | sandbox | 11.409 | 11.497 | 11.028 | 11.607 | 0.228 |
| R1 | total | 15.056 | 15.082 | 14.464 | 15.629 | 0.423 |
| R1 | use | 0.163 | 0.16 | 0.147 | 0.186 | 0.016 |
| R2 | analysis | 0.765 | 0.69 | 0.566 | 0.966 | 0.181 |
| R2 | install | 10.033 | 9.975 | 9.499 | 10.907 | 0.528 |
| R2 | sandbox | 12.052 | 12.325 | 11.274 | 12.583 | 0.572 |
| R2 | total | 15.715 | 15.844 | 14.92 | 16.382 | 0.683 |
| R2 | use | 0.37 | 0.17 | 0.133 | 0.695 | 0.295 |
| R3 | analysis | 0.311 | 0.306 | 0.25 | 0.387 | 0.057 |
| R3 | install | 2.653 | 2.619 | 2.538 | 2.77 | 0.107 |
| R3 | sandbox | 4.482 | 4.494 | 4.195 | 4.889 | 0.261 |
| R3 | total | 7.686 | 7.479 | 7.035 | 9.164 | 0.858 |
| R3 | use | 0.167 | 0.14 | 0.124 | 0.241 | 0.05 |
| R4 | analysis | 0.382 | 0.34 | 0.307 | 0.479 | 0.081 |
| R4 | install | 3.18 | 3.143 | 2.679 | 3.746 | 0.505 |
| R4 | sandbox | 5.121 | 4.891 | 4.23 | 6.406 | 0.862 |
| R4 | total | 8.405 | 8.184 | 7.436 | 9.911 | 1.002 |
| R4 | use | 0.156 | 0.149 | 0.124 | 0.184 | 0.027 |
| S1 | analysis | 0.351 | 0.379 | 0.283 | 0.422 | 0.062 |
| S1 | install | 2.964 | 2.784 | 2.636 | 3.81 | 0.486 |
| S1 | sandbox | 4.934 | 4.619 | 4.169 | 6.312 | 0.908 |
| S1 | total | 8.682 | 8.322 | 6.929 | 12.08 | 2.069 |
| S1 | use | 0.175 | 0.159 | 0.107 | 0.29 | 0.071 |
| S2 | analysis | 0.365 | 0.339 | 0.264 | 0.538 | 0.112 |
| S2 | install | 3.491 | 3.571 | 2.899 | 3.867 | 0.361 |
| S2 | sandbox | 5.392 | 5.472 | 4.315 | 6.111 | 0.691 |
| S2 | total | 9.058 | 8.399 | 7.368 | 11.585 | 1.647 |
| S2 | use | 0.266 | 0.179 | 0.102 | 0.708 | 0.249 |
| S3 | analysis | 0.407 | 0.374 | 0.27 | 0.711 | 0.178 |
| S3 | install | 3.333 | 3.255 | 2.682 | 4.239 | 0.571 |
| S3 | sandbox | 5.427 | 5.198 | 4.408 | 7.217 | 1.063 |
| S3 | total | 8.897 | 8.477 | 7.73 | 11.736 | 1.65 |
| S3 | use | 0.268 | 0.257 | 0.175 | 0.389 | 0.087 |
| S4 | analysis | 0.328 | 0.316 | 0.247 | 0.407 | 0.067 |
| S4 | install | 2.659 | 2.623 | 2.602 | 2.772 | 0.069 |
| S4 | sandbox | 14.57 | 14.426 | 14.391 | 15.19 | 0.347 |
| S4 | total | 17.957 | 17.889 | 17.423 | 18.457 | 0.423 |
| S4 | use | 10.069 | 10.068 | 10.052 | 10.086 | 0.012 |
| S4b | analysis | 0.266 | 0.265 | 0.243 | 0.29 | 0.022 |
| S4b | install | 2.602 | 2.599 | 2.382 | 2.838 | 0.178 |
| S4b | sandbox | 4.299 | 4.168 | 4.078 | 4.886 | 0.333 |
| S4b | total | 7.338 | 7.357 | 6.9 | 7.665 | 0.287 |
| S4b | use | 0.267 | 0.212 | 0.09 | 0.677 | 0.235 |

## Target checks

| Target | Result |
| --- | --- |
| audit accuracy | met |
| comparison correctness | met |
| consistent | met |
| detection every run | met |
| expected scan outcomes | met |
| false alarms zero | met |
| incomplete correct | met |
| mean total under 60 s | met |
| s3 install findings zero | met |
| unexpected findings zero | met |

Evidence: JSON reports are in `scenarios/`; one row per run is in `runs.csv`.
