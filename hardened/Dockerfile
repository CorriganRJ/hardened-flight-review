FROM dhi.io/python:3.13-debian13-dev@sha256:9b69e06246b2c90932bebc3e4b357c05393a88a445eae9de9a66397d2f103cbc AS build
COPY hardened/runtime.lock /runtime.lock
RUN python -m pip install --no-cache-dir --no-compile --require-hashes --only-binary=:all: --no-binary=simplekml,smopy --target=/deps -r /runtime.lock && mkdir /storage

FROM --platform=$BUILDPLATFORM dhi.io/python:3.13-debian13-dev@sha256:9b69e06246b2c90932bebc3e4b357c05393a88a445eae9de9a66397d2f103cbc AS compiler
WORKDIR /src
RUN apt-get update -o APT::Update::Error-Mode=any && apt-get install -y --no-install-recommends gcc-x86-64-linux-gnu gcc-aarch64-linux-gnu libc6-dev-amd64-cross libc6-dev-arm64-cross
ADD --checksum=sha256:c3408626159420e3096ff78825648787eb92e3e1250ecbae1ea096cfeb1fd782 https://www.sqlite.org/2026/sqlite-amalgamation-3550000.zip /src/sqlite.zip
RUN python -m zipfile -e sqlite.zip .
COPY hardened/sqlite-package.sh .
ARG TARGETARCH
RUN sh sqlite-package.sh "$TARGETARCH"

FROM dhi.io/python:3.13-debian13@sha256:16bb47eca927b3b906efa310a874290382af7be42cb7f88b915241b1ac71f41c AS runtime
FROM dhi.io/python:3.13-debian13-dev@sha256:9b69e06246b2c90932bebc3e4b357c05393a88a445eae9de9a66397d2f103cbc AS patched
COPY --from=runtime / /rootfs/
COPY --from=compiler /sqlite.deb /
# DHI stores both a dpkg status file and individual status.d records.
RUN dpkg --root=/rootfs --no-triggers --install /sqlite.deb && \
    dpkg-deb -f /sqlite.deb > /rootfs/var/lib/dpkg/status.d/libsqlite3-0 && \
    dpkg-query --admindir=/rootfs/var/lib/dpkg -W libsqlite3-0

FROM scratch
COPY --from=patched /rootfs/ /
ENV PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin PYTHON_VERSION=3.13.18 SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
LABEL org.opencontainers.image.source="https://github.com/CorriganRJ/hardened-flight-review"
ENV PYTHONPATH=/deps PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp OPENBLAS_NUM_THREADS=1
COPY --from=build /deps /deps
COPY --from=build --chown=65532:65532 /storage /opt/data
WORKDIR /opt/service
COPY LICENSE.md app/setup_db.py app/serve.py app/config_default.ini hardened/start.py ./
COPY app/plot_app/ plot_app/
COPY app/tornado_handlers/ tornado_handlers/
USER 65532:65532
EXPOSE 5006
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s CMD ["/usr/bin/python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:5006/upload',timeout=4).close()"]
ENTRYPOINT ["/usr/bin/python","start.py"]
