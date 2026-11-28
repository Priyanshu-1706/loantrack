# ---- stage 1: assemble static files ----
FROM alpine:3.20 AS build
WORKDIR /site
COPY index.html .

# ---- stage 2: unprivileged nginx (runs as non-root, port 8080) ----
FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /site /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD wget -qO- http://127.0.0.1:8080/healthz || exit 1
