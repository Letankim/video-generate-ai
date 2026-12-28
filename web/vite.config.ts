import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  build: {
    outDir: 'dist/client',
    emptyOutDir: true,
  },
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:8787',
      '/v': 'http://localhost:8787',
      '/kc': 'http://localhost:8787',
      '/kt': 'http://localhost:8787',
      '/anime': 'http://localhost:8787',
      '/img': 'http://localhost:8787',
      '/a/': 'http://localhost:8787',
    },
  },
});
