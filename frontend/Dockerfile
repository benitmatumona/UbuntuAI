# Build stage
FROM node:20-slim AS build
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
# Vite bakes VITE_* vars in at build time, not runtime — this must be passed
# as a build arg (Railway/Render: set it as a service variable, and it will
# be forwarded here automatically when building from this Dockerfile).
ARG VITE_API_BASE_URL
ENV VITE_API_BASE_URL=${VITE_API_BASE_URL}
RUN npm run build

# Serve stage
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf.template
EXPOSE 80
# Railway/Render inject $PORT at runtime; substitute ONLY that variable
# (envsubst '$PORT' explicitly, so nginx's own $uri etc. are left alone),
# falling back to 80 for local docker-compose use where PORT isn't set.
CMD ["sh", "-c", "export PORT=${PORT:-80} && envsubst '$PORT' < /etc/nginx/conf.d/default.conf.template > /etc/nginx/conf.d/default.conf && nginx -g 'daemon off;'"]
