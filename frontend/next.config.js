/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  reactStrictMode: true,
  experimental: {
    serverActions: {
      allowedOrigins: ['localhost:3100', 'bible.grobbelaar.qzz.io'],
    },
  },
};

module.exports = nextConfig;
