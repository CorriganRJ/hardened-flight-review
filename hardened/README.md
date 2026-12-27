# Hardened Flight Review

Independent evaluation build of [PX4 Flight Review](https://github.com/PX4/flight_review).
No PX4 affiliation or endorsement. The upstream BSD terms remain in LICENSE.md.
The upstream Compose files still build the original stack. Use the commands below for this variant.

## Branches

Use `hardened` for the image, dependency locks, evidence tooling and publishing.
The old fork `main` retains the original prerelease history. Use PX4's actual
`upstream/main` as the starting point for contributions. Never submit the whole
distribution branch to PX4.

```sh
git remote add upstream https://github.com/PX4/flight_review.git  # once per clone
git fetch upstream main
git switch --no-track -c upstream-candidate/short-topic upstream/main
# Commit just the reusable change and its tests.
git diff --stat upstream/main...HEAD
git push -u origin HEAD
```

Review the candidate against PX4 main, then merge the focused branch into
`hardened` if appropriate. Sync future PX4 changes by merging upstream/main
into hardened after testing. The first candidate is
[the runtime settings change](https://github.com/CorriganRJ/hardened-flight-review/commit/4128bea).
It contains only application configuration. Open any upstream PR separately after review.

## Run locally

```sh
docker run --rm -p 127.0.0.1:5006:5006 --read-only --cap-drop=ALL \
  --security-opt=no-new-privileges --pids-limit 128 --memory 2g \
  --tmpfs /tmp:rw,nosuid,nodev,noexec,size=128m,mode=1777 \
  -v flight-review-data:/opt/data \
  ghcr.io/corriganrj/hardened-flight-review:ba8f5ea-h2-rc1
```

Open http://localhost:5006. The data volume contains logs and SQLite state.
Back it up before upgrades. Initialization checks the schema on startup.
Use a private volume writable by UID 65532. For disposable testing replace the volume with
`--tmpfs /opt/data:rw,nosuid,nodev,noexec,size=192m,uid=65532,gid=65532,mode=0700`.

Set DOMAIN to the exact browser host and port for WebSockets and generated links.
Set FLIGHT_REVIEW_PROTOCOL=https behind TLS. The container listens on port 5006.
Mount optional settings read-only at /opt/service/config_user.ini.
PX4 metadata downloads require network access. The upstream default upload selection
is Public. Keep the service local and use test data. There is no access gateway here.
Do not expose it to untrusted uploads without further review and controls.
The 60 second log timeout only covers the upstream main-thread loader.

### 3D replay

For logs with global position data, an empty `cesium_api_key` uses the bundled
Natural Earth map. Detail is limited at flight scale. Replay shifts the entire
track vertically so the lower of takeoff and the lowest sample sits two meters
above a flat surface. Use the plots for logged altitude. The map cannot show
terrain clearance. Configuring a Cesium ion key restores online imagery and
terrain sampling. Browser users can see that key.

Run `python3 hardened/test_replay.py` with Jinja2 installed to check both modes.

## Build and check

```sh
git submodule update --init --recursive
docker buildx build --platform linux/arm64,linux/amd64 --load --provenance=false \
  -t hardened-flight-review:local -f hardened/Dockerfile .
curl -fsSL https://raw.githubusercontent.com/PX4/pyulog/07efc5ba91eea280fa48b6f8a061c9512c7b5c2b/test/sample.ulg -o sample.ulg
python3 hardened/smoke.py 5006 sample.ulg
```

Run the local image first using the command above with the local tag. Test each platform
separately with --platform and a matching DOMAIN and host port. The smoke test verifies
the upstream sample hash and uploads a private test log to the local instance.
Confirm Bokeh charts in a browser. Use Docker with a multi-platform image store.
The DHI builder installs hash-locked runtime requirements, excluding notebook and lint tools.
The runtime uses a separate DHI Python image without the builder. Lock regeneration is
documented at the top of runtime.lock. Review the resolved dependencies before building.

## SQLite maintenance

The fork replaces DHI's libsqlite3-0 with a local package built from the
checksum-pinned [SQLite amalgamation](https://sqlite.org/download.html).
The source package is sqlite-amalgamation. DHI's sqlite3 advisory matches no
longer cover it. Check upstream separately for every build and database update.
Keep the version, CPE, checksum and expected source ID synchronized.

```sh
docker exec -i CONTAINER python -B - < hardened/check_sqlite.py
grype 'cpe:2.3:a:sqlite:sqlite:3.55.0:*:*:*:*:*:*:*' -o json > sqlite-upstream.json
```

Run the runtime check on both platforms. Review version matches against the
compiled modules. This build omits FTS5. Custom databases using FTS5 require
a different build. Stop writes and back up the data volume before upgrading.
For rollback, restore that backup into a separate volume with the previous tag.

## Promotion

Export the tested tag with docker save -o flight.tar. Export each platform separately with
docker save --platform linux/ARCH and scan each export with a DHI-aware Grype release. Match each reported
architecture and image config digest to the corresponding OCI manifest before release.
Review all findings. Attach the combined archive, scans and CycloneDX inventories to a
versioned prerelease. Manually dispatch publish-verified.yml from hardened with the archive and OCI
index SHA-256 values from local verification. It copies the image without rebuilding
and checks the registry index and both manifests. Use a new version for every change.

ReleaseDNA tracks one repository per subject and one version per subject in a draft.
The AMD64 subject pins the AMD64 child of the main image. The ARM64 subject pins the
identical ARM64 manifest mirrored to `ghcr.io/corriganrj/hardened-flight-review-arm64`.
Use the main multi-platform tag for normal pulls.
