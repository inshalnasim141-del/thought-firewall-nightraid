import type { Metadata, Viewport } from "next";
import { Space_Grotesk, JetBrains_Mono, Sora } from "next/font/google";
import "./globals.css";

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-display",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

const sora = Sora({
  subsets: ["latin"],
  variable: "--font-body",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Thought Firewall | AI-Powered Social Media Threat Detection",
  description:
    "Advanced multi-agent AI system that detects scams, manipulation, and misinformation in social media content in real-time. Protect yourself from digital threats.",
  keywords: ["AI", "threat detection", "social media", "scam detection", "misinformation", "cybersecurity"],
  openGraph: {
    title: "Thought Firewall - AI Threat Detection",
    description: "Detect social media scams and manipulation with multi-agent AI",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: "Thought Firewall - AI Threat Detection",
    description: "Detect social media scams and manipulation with multi-agent AI",
  },
};

export const viewport: Viewport = {
  themeColor: "#030308",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="en"
      className={`${spaceGrotesk.variable} ${jetbrainsMono.variable} ${sora.variable}`}
    >
      <body>{children}</body>
    </html>
  );
}
