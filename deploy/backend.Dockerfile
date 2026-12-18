ARG CPU_BASE
FROM ${CPU_BASE} AS wheels
COPY --from=dependencies / /offline/
RUN --network=none python -m pip install --no-index --no-cache-dir --only-binary=:all: --find-links=/offline --require-hashes --target=/opt/site -r /offline/linux-cpu.lock
FROM ${CPU_BASE}
WORKDIR /package
COPY --from=wheels /opt/site /opt/site
COPY deploy/staging_target.py /opt/staging_target.py
COPY deploy/container_entry.py /opt/entry.py
ENV PYTHONPATH=/opt/site PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=2
USER 10001:10001
HEALTHCHECK --interval=20s --timeout=5s --start-period=90s CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:18130/api/v1/health/database', timeout=3)"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["python","/opt/entry.py"]

