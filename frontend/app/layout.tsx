import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "SchoolOS AI — The School Intelligence Platform", description: "A connected school experience from assessment to understanding to action." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
