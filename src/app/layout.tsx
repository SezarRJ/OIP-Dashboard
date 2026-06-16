import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { Toaster } from "@/components/ui/toaster";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "OIP - Opportunity Intelligence Platform",
  description: "AI-powered opportunity radar for detecting and scoring cross-border trade opportunities across Middle East markets.",
  keywords: ["OIP", "Opportunity Intelligence", "Trade Intelligence", "Market Analysis", "Risk Scoring", "Pipeline"],
  authors: [{ name: "OIP Team" }],
  icons: {
    icon: "https://z-cdn.chatglm.cn/z-ai/static/logo.svg",
  },
  openGraph: {
    title: "OIP - Opportunity Intelligence Platform",
    description: "AI-powered opportunity radar for cross-border trade intelligence",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "OIP - Opportunity Intelligence Platform",
    description: "AI-powered opportunity radar for cross-border trade intelligence",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased bg-background text-foreground`}
      >
        {children}
        <Toaster />
      </body>
    </html>
  );
}
