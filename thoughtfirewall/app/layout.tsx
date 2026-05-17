import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Thought Firewall | Social Media Threat Detector",
  description:
    "AI-powered multi-agent system to detect social media scams, manipulation, and misinformation in real time.",
  openGraph: {
    title: "Thought Firewall",
    description: "Detect social media scams and manipulation with AI",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;600;700;900&family=Rajdhani:wght@300;400;500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
