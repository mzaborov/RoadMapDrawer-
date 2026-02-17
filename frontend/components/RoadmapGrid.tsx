"use client";

import { RoadmapData } from "@/types/roadmap";
import ThemeSwimlane from "./ThemeSwimlane";

interface RoadmapGridProps {
  data: RoadmapData;
}

export default function RoadmapGrid({ data }: RoadmapGridProps) {
  const { quarters, themes } = data;

  return (
    <div style={{ overflow: "auto", maxHeight: "100vh" }}>
      <table
        style={{
          borderCollapse: "collapse",
          tableLayout: "fixed",
          minWidth: "100%",
        }}
      >
        {/* Заголовки кварталов */}
        <thead>
          <tr>
            <th
              style={{
                position: "sticky",
                left: 0,
                top: 0,
                zIndex: 10,
                backgroundColor: "#263238",
                color: "#fff",
                padding: "10px 12px",
                fontSize: 13,
                fontWeight: 600,
                minWidth: 220,
                maxWidth: 280,
                borderRight: "2px solid #ccc",
                textAlign: "left",
              }}
            >
              Тема / Группа
            </th>
            {quarters.map((q) => (
              <th
                key={q}
                style={{
                  position: "sticky",
                  top: 0,
                  zIndex: 5,
                  backgroundColor: "#263238",
                  color: "#fff",
                  padding: "10px 8px",
                  fontSize: 12,
                  fontWeight: 600,
                  minWidth: 150,
                  borderRight: "1px solid #37474F",
                  textAlign: "center",
                }}
              >
                {q}
              </th>
            ))}
          </tr>
        </thead>

        <tbody>
          {themes.map((theme) => (
            <ThemeSwimlane
              key={theme.code}
              theme={theme}
              quarters={quarters}
            />
          ))}
        </tbody>
      </table>
    </div>
  );
}
