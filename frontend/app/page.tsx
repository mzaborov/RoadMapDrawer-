"use client";

import { useEffect, useState } from "react";
import { RoadmapData } from "@/types/roadmap";
import RoadmapGrid from "@/components/RoadmapGrid";

export default function Home() {
  const [data, setData] = useState<RoadmapData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/roadmap.json")
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((json: RoadmapData) => setData(json))
      .catch(() =>
        setError(
          "Не удалось загрузить roadmap.json. Запустите парсер: python backend/parser.py <файл.xls>"
        )
      );
  }, []);

  if (error) {
    return (
      <div style={{ padding: 40, textAlign: "center", color: "#c62828" }}>
        <h2>Ошибка загрузки данных</h2>
        <p>{error}</p>
      </div>
    );
  }

  if (!data) {
    return (
      <div style={{ padding: 40, textAlign: "center", color: "#666" }}>
        Загрузка...
      </div>
    );
  }

  const totalCaps = data.themes.reduce(
    (sum, t) => sum + t.groups.reduce((s, g) => s + g.capabilities.length, 0),
    0
  );
  const totalGroups = data.themes.reduce((sum, t) => sum + t.groups.length, 0);

  return (
    <div>
      <div
        style={{
          padding: "12px 20px",
          backgroundColor: "#1565C0",
          color: "#fff",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <h1 style={{ margin: 0, fontSize: 18 }}>Дорожная карта BCM</h1>
        <span style={{ fontSize: 12, opacity: 0.8 }}>
          {data.themes.length} тем · {totalGroups} групп · {totalCaps}{" "}
          capabilities
        </span>
      </div>
      <RoadmapGrid data={data} />
    </div>
  );
}
