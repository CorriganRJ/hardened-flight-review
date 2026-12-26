FROM dhi.io/python:3.13-debian13-dev@sha256:9dc7b0ec94ae2c1ff7565ba3a483ed50db32e5b7f8b98e3dc6c7b87d2382361d AS build
COPY hardened/runtime.lock /runtime.lock
RUN python -m pip install --no-cache-dir --no-compile --require-hashes --only-binary=:all: --no-binary=simplekml,smopy --target=/deps -r /runtime.lock && mkdir /storage

FROM dhi.io/python:3.13-debian13@sha256:b64a5ab167339b90dbf354078c3cb6dd597816537cd7969fd436f65b851bd982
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
