"use client";

import { Capability, Signal } from "@/types/roadmap";

const SIGNAL_COLORS: Record<Signal, string> = {
  green: "#4CAF50",
  yellow: "#FFC107",
  red: "#F44336",
  default: "#90CAF9",
};

export default function CapabilityBlock({ cap }: { cap: Capability }) {
  const bgColor = SIGNAL_COLORS[cap.signal] || SIGNAL_COLORS.default;

  return (
    <div
      style={{
        backgroundColor: bgColor,
        color: cap.signal === "yellow" ? "#333" : "#fff",
        padding: "4px 6px",
        borderRadius: 4,
        fontSize: 11,
        lineHeight: 1.3,
        marginBottom: 3,
        minWidth: 120,
        wordBreak: "break-word",
      }}
      title={`${cap.code}\n${cap.name}\nСтатус: ${cap.status}`}
    >
      <div style={{ fontSize: 9, opacity: 0.8 }}>{cap.code}</div>
      <div>{cap.name}</div>
    </div>
  );
}
