import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Agent CFO — The spend-governor for autonomous agents",
  description:
    "The control layer that lets an AI agent earn, spend, and reinvest inside a policy it cannot exceed — every dollar logged, anything over cap escalated to a human.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-base text-[#E6EDE9] antialiased">
        {children}
      </body>
    </html>
  );
}
