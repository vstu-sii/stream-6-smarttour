import type { AactConfig } from "aact";
const config: AactConfig = {
  source: { type: "plantuml", path: "./docs/architecture/container.puml" },
  rules: { acyclic: true, dbPerService: true, crud: {repoNamePatterns: ["api"]} }
};
export default config;
