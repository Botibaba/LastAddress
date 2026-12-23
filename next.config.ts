import type { NextConfig } from 'next';
const config:NextConfig={poweredByHeader:false,outputFileTracingIncludes:{"/api/**":["./public/data/**/*"]}};
export default config;
