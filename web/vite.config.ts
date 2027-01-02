import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  build: {
    outDir: 'dist/client',
    emptyOutDir: true,
    rollupOptions: {
      output: {
        manualChunks: {
          'vendor-antd': ['react', 'react-dom', 'antd'],
          'vendor-icons': ['@ant-design/icons'],
          'studio-stats': [
            './src/data/componentStats.ts',
            './src/data/sceneStats.ts',
            './src/data/studioStats.ts',
          ],
          'scene-catalog': ['./src/data/sceneCatalog.ts'],
          'component-catalog': ['./src/data/componentCatalog.ts'],
          'templates-data': ['./src/data/templates.ts'],
        },
      },
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:8787',
      '/v': 'http://localhost:8787',
      '/kc': 'http://localhost:8787',
      '/kt': 'http://localhost:8787',
      '/bt': 'http://localhost:8787',
      '/tl': 'http://localhost:8787',
      '/sc': 'http://localhost:8787',
      '/cg': 'http://localhost:8787',
      '/shared': 'http://localhost:8787',
      '/anime': 'http://localhost:8787',
      '/img': 'http://localhost:8787',
      '/a/': 'http://localhost:8787',
    },
  },
});
