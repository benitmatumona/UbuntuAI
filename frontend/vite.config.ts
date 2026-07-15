import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// UbuntuAI frontend Vite config
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      // Forward /api calls to the FastAPI backend during local dev
      "/api": "http://localhost:8000"
    }
  }
});
