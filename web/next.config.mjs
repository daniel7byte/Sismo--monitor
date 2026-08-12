/** @type {import('next').NextConfig} */
const backend = process.env.SISMO_API ?? "http://127.0.0.1:8000";

const nextConfig = {
  reactStrictMode: true,
  // Empaquetado minimo para la imagen de Docker.
  output: "standalone",
  // El dashboard habla con el backend de Python a traves de /api/* del mismo origen,
  // asi el navegador no tiene que lidiar con CORS ni con SSE entre puertos distintos.
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${backend}/api/:path*` }];
  },
};

export default nextConfig;
