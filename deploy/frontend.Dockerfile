ARG NODE_BASE
ARG NGINX_BASE
FROM ${NODE_BASE} AS build
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN --network=none --mount=type=bind,from=npmcache,target=/cache cp -r /cache /tmp/npm && npm ci --offline --cache /tmp/npm --no-audit --no-fund
COPY frontend/index.html frontend/tsconfig.json frontend/vite.config.ts ./
COPY frontend/src/ ./src/
RUN --network=none VITE_API_BASE_URL=/ npm run build
RUN --network=none node -e "const fs=require('fs'),p=require('./node_modules/.package-lock.json').packages; fs.writeFileSync('/web/inventory.json',JSON.stringify(Object.entries(p).map(([dir])=>{const {name,version}=require('./'+dir+'/package.json');return {name,version}})))"
FROM scratch AS inventory
COPY --from=build /web/inventory.json /npm.json
FROM ${NGINX_BASE}
COPY --from=build /web/dist/ /srv/web/
COPY deploy/nginx.conf /etc/nginx/nginx.conf
USER 101:101
STOPSIGNAL SIGQUIT
ENTRYPOINT ["nginx","-g","daemon off;"]

