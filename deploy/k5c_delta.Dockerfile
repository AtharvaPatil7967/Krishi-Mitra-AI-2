ARG PARENT
FROM ${PARENT}
ARG ACCOUNT
USER 0:0
RUN --network=none --mount=type=bind,source=.,target=/security set -eu; cd /security; sha256sum -c SHA256SUMS; \
    DEBIAN_FRONTEND=noninteractive apt-get --no-install-recommends --no-remove -y install /security/*.deb; \
    test -z "$(dpkg --audit)"
USER ${ACCOUNT}

