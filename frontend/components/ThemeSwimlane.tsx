"use client";

import { useState } from "react";
import { Theme } from "@/types/roadmap";
import GroupRow from "./GroupRow";

interface ThemeSwimlaneProps {
  theme: Theme;
  quarters: string[];
}

export default function ThemeSwimlane({ theme, quarters }: ThemeSwimlaneProps) {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <>
      {/* Заголовок темы */}
      <tr
        onClick={() => setCollapsed(!collapsed)}
        style={{ cursor: "pointer" }}
      >
        <td
          colSpan={quarters.length + 1}
          style={{
            position: "sticky",
            left: 0,
            zIndex: 3,
            backgroundColor: "#1565C0",
            color: "#fff",
            padding: "8px 12px",
            fontSize: 13,
            fontWeight: 600,
            borderBottom: "2px solid #0D47A1",
          }}
        >
          <span style={{ marginRight: 8, fontSize: 10 }}>
            {collapsed ? "▶" : "▼"}
          </span>
          <span style={{ fontSize: 10, opacity: 0.7, marginRight: 6 }}>
            {theme.code}
          </span>
          {theme.name}
          <span style={{ marginLeft: 12, fontSize: 11, opacity: 0.7 }}>
            ({theme.groups.length} групп)
          </span>
        </td>
      </tr>

      {/* Группы внутри темы */}
      {!collapsed &&
        theme.groups.map((group) => (
          <GroupRow key={group.code} group={group} quarters={quarters} />
        ))}
    </>
  );
}
