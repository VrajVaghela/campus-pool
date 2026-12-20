import type { NextConfig } from "next";

const api = process.env.API_PROXY_URL || "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  async rewrites() {
    return [{ source: "/backend/:path*", destination: `${api}/:path*` }];
  },
  eslint: { ignoreDuringBuilds: true },
};

export default nextConfig;
