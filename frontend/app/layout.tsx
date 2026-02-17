import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "RoadMap Drawer",
  description: "Визуализация дорожной карты business capabilities",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ru">
      <body style={{ margin: 0, fontFamily: "system-ui, -apple-system, sans-serif" }}>
        {children}
      </body>
    </html>
  );
}
