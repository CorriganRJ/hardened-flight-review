# Flight Review image comparison

I compared the [upstream application](https://github.com/PX4/flight_review/tree/ba8f5ea50c5147e84d9eeb10d09a56f16327d16b/app) with [the H2 evaluation](https://github.com/CorriganRJ/hardened-flight-review/releases/tag/ba8f5ea-h2-rc1) on December 26, 2026 Pacific. This is a local reconstruction of the upstream Dockerfile. PX4 did not publish these images or endorse the fork.

| Linux | Upstream CVE IDs | H2 CVE IDs | Upstream only | Shared | H2 only |
| --- | ---: | ---: | ---: | ---: | ---: |
| AMD64 | 74 | 10 | 72 | 2 | 8 |
| ARM64 | 74 | 10 | 72 | 2 | 8 |

Count each CVE once per platform and image across primary and related advisory IDs. A CVE can have many matches. The [comparison data](comparison.json) includes every match as package, version, advisory, severity and CVE references, plus report hashes and image identities. Empty reference lists stay visible. Keep architectures separate.

| Image | Platform | Matches | Critical | High | Medium | Low | Negligible | Unknown | Without CVE |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| upstream | amd64 | 142 | 0 | 2 | 129 | 9 | 2 | 0 | 0 |
| h2 | amd64 | 34 | 0 | 0 | 23 | 6 | 5 | 0 | 0 |
| upstream | arm64 | 137 | 0 | 2 | 124 | 9 | 2 | 0 | 0 |
| h2 | arm64 | 34 | 0 | 0 | 23 | 6 | 5 | 0 | 0 |

## What the counts mean

On each upstream platform, the two high matches belong to a single ID, CVE-2026-150246, reported against both `login` and `passwd`. The two IDs shared by both builds on each platform were CVE-2026-137940 and CVE-2025-66382. Eight IDs appeared only in the hardened report.

I verified that Python loaded SQLite 3.45.1 with FTS5 enabled upstream and 3.55.0 with FTS5 disabled in H2 on both platforms. Grype version-only CPE lookups returned 63 SQLite records upstream and 13 for H2. Those lookups do not resolve Ubuntu backports, duplicates or build options. I excluded both from the table.

On both upstream builds, the [sample log check](smoke.py) passed locally, including upload, browsing, statistics and byte-identical download. Chromium rendered the plot canvases with external requests blocked. That smoke test covers one trusted log and does not qualify every chart or production use.

## Interpretation

The upstream image uses Ubuntu Noble and installs the upstream Python requirements, including Jupyter and pylint. H2 uses a Docker Hardened Images runtime and a separate Python lock. Package removal, differences in distribution advisories and missing coverage can all change the counts. I make no claim that every absent ID was fixed or exploitable.

The [separate SQLite check](https://github.com/CorriganRJ/hardened-flight-review/releases/download/ba8f5ea-h2-rc1/sqlite-upstream.json) is an advisory lookup, excluded from both image totals. The custom SQLite build changes package matching. See the [release notes](https://github.com/CorriganRJ/hardened-flight-review/releases/tag/ba8f5ea-h2-rc1) for the five high records and FTS5 compatibility limits.

## Repeat the comparison

1. Check out PX4 commit `ba8f5ea50c5147e84d9eeb10d09a56f16327d16b`. Build its unchanged app/Dockerfile with app as context, excluding nginx, for linux/amd64 and linux/arm64. The Ubuntu Noble index was `sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09`. A later rebuild can resolve different packages.
2. Verify each H2 child manifest against the [published index](https://github.com/CorriganRJ/hardened-flight-review/releases/tag/ba8f5ea-h2-rc1). Export each platform separately with Docker save. Verify the config digest, architecture and ordered filesystem layer IDs before counting.
3. Use Grype 0.124.0 (`darwin_arm64 archive sha256:0b7a3ebc5060c8b5d45c3f888c8d51c7d07b722326618c4bd3b1cfcffc5ed2e8`) on all four Docker archives with default matchers and no ignored matches. The database was built 2026-12-26T06:18:44Z, archive SHA-256 `55aae19139e6bdd08776f0807ac9e1bfa42e316e2e54791e0ad03601f3b992fb`. Disable automatic updates during the run. If this database is unavailable, scan all four with one new snapshot and label the results separately.
4. Compare sets of primary and related IDs matching the CVE naming convention. Review package versions and platform applicability before making remediation decisions.
