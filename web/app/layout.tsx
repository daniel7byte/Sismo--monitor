import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sismo Monitor · Cali",
  description: "Monitoreo sísmico en vivo e histórico de alertas para Cali y el Pacífico colombiano",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es-CO">
      <body>{children}</body>
    </html>
  );
}
