import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const target = process.env.VITE_PROXY_TARGET || "http://localhost:8000";
export default defineConfig({
  plugins: [react()],
  test: { environment: "jsdom", globals: true, testTimeout: 15000 },
  server: { host: true, port: 5173, proxy: { "/api": target, "/health": target } },
});
