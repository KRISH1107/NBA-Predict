import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "NBA Predict",
  description: "Predictive analytics for NBA games",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
