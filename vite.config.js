import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  build: {
    lib: {
      entry: "src/index.js",
      name: "TravelLeadWidget",
      fileName: "travel-lead-widget",
      formats: ["iife"],   // single JS file, drops onto any webpage
    },
    rollupOptions: {
      external: [],        // bundle everything - no external deps on host page
    },
  },
  define: {
    // Injected at build time - override with env vars
    __API_URL__: JSON.stringify(process.env.VITE_API_URL || "http://localhost:8000"),
  },
});
