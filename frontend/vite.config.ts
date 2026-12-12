import { defineConfig } from "vite";

export default defineConfig({
  server: {
    host: "127.0.0.1",
    port: 5414,
    strictPort: true,
    proxy: { "/api": "http://127.0.0.1:8414" },
  },
});
