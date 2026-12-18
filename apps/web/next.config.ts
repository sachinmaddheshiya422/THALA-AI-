import type { NextConfig } from 'next';
const config: NextConfig = { allowedDevOrigins: ['*.e2b.app'], async rewrites(){ return [{ source:'/api/:path*', destination:'http://127.0.0.1:8000/:path*' }]; } };
export default config;
