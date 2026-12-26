import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "NEXUS AI by Vinay", description: "Autonomous Intelligence Platform built by Vinay" };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
