import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
// IMPORT YOUR LAYOUT HERE
import { AppLayout } from "@/components/layout/AppLayout";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "VectorLens Engine",
  description: "Enterprise RAG & Vector Engine",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} bg-zinc-950 text-zinc-50 antialiased`}>
        {/* WRAP THE CHILDREN IN THE LAYOUT */}
        <AppLayout>{children}</AppLayout>
      </body>
    </html>
  );
}
