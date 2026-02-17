"use client";

import { Group } from "@/types/roadmap";
import CapabilityBlock from "./CapabilityBlock";

interface GroupRowProps {
  group: Group;
  quarters: string[];
}

export default function GroupRow({ group, quarters }: GroupRowProps) {
  return (
    <tr>
      {/* Левая колонка: название группы */}
      <td
        style={{
          position: "sticky",
          left: 0,
          zIndex: 2,
          backgroundColor: "#fff",
          borderRight: "2px solid #ccc",
          borderBottom: "1px solid #e0e0e0",
          padding: "4px 8px",
          fontSize: 12,
          fontWeight: 500,
          minWidth: 220,
          maxWidth: 280,
          verticalAlign: "top",
        }}
      >
        <div style={{ fontSize: 9, color: "#888" }}>{group.code}</div>
        <div>{group.name}</div>
      </td>

      {/* Ячейки по кварталам */}
      {quarters.map((q) => {
        const caps = group.capabilities.filter((c) => c.quarters.includes(q));
        return (
          <td
            key={q}
            style={{
              borderBottom: "1px solid #e0e0e0",
              borderRight: "1px solid #eee",
              padding: 4,
              verticalAlign: "top",
              minWidth: 150,
            }}
          >
            {caps.map((cap) => (
              <CapabilityBlock key={cap.code} cap={cap} />
            ))}
          </td>
        );
      })}
    </tr>
  );
}
