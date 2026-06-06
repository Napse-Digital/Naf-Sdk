import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Deploy em VPS Hostinger (NÃO Vercel): build self-contained.
  // Gera `.next/standalone/server.js` com deps mínimas para rodar via
  // `node server.js` ou container Docker no host.
  output: "standalone",
};

export default nextConfig;
