import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "SchoolOS AI", description: "School workflow — assessment to progress" };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
