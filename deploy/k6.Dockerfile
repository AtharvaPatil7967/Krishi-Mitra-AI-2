# Offline local rebuild. k6_web.ps1 validates the parent ID before building.
FROM km-k5c-web:patched
USER 0:0
RUN --network=none mv /srv/web /srv/prior-web
COPY dist/ /srv/web/
USER 101:101

