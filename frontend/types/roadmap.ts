export type Signal = "green" | "yellow" | "red" | "default";

export interface Capability {
  code: string;
  name: string;
  status: string;
  signal: Signal;
  quarters: string[];
}

export interface Group {
  code: string;
  name: string;
  signal: Signal;
  capabilities: Capability[];
}

export interface Theme {
  code: string;
  name: string;
  signal: Signal;
  groups: Group[];
}

export interface RoadmapData {
  quarters: string[];
  themes: Theme[];
}
