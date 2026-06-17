# Pre-built approach: Next.js is built on the host with `npm run build`.
# The Dockerfile simply packages the standalone output into a slim runtime.
# This avoids npm network issues inside Docker build.
#
# Build steps (on host before docker build):
#   cd frontend && npm ci && npm run build
#
FROM node:20-slim AS runner
WORKDIR /app
ENV NODE_ENV=production

# Copy the pre-built standalone Next.js output from the host
COPY .next/standalone ./
COPY .next/static ./.next/static
COPY public ./public

EXPOSE 3000
CMD ["node", "server.js"]
