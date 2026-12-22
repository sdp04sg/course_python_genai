import { defineConfig } from 'vite'

export default defineConfig({
  // The Python worker imports Pyodide as an ES module, so build workers as ES modules too.
  worker: { format: 'es' },
  server: {
    proxy: {
      '/api': 'http://127.0.0.1:8000',
      '/docs': 'http://127.0.0.1:8000',
      '/openapi.json': 'http://127.0.0.1:8000',
    },
  },
})
