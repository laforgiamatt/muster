FROM node:24-bookworm-slim
WORKDIR /srv
COPY runtime/node_modules/ node_modules/
COPY package.json local-bundle.js server.js local.js ./
COPY local/schema.sql local/schema.sql
RUN mkdir data && chown node:node data
COPY public/ public/

RUN chmod -R a+rX /srv
USER node
ENV CONTAINER=1
CMD ["node","local.js"]
