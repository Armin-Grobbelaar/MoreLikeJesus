# Pre-built approach: Next.js is built on the host with `npm run build`.
# The Dockerfile packages the standalone output into a slim runtime.
FROM node:20-slim AS runner
WORKDIR /app
ENV NODE_ENV=production

COPY .next/standalone ./
COPY .next/static ./.next/static
COPY public ./public

EXPOSE 3000
CMD ["node", "server.js"]
