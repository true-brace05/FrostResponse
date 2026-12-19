import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  base: '/',
  build: {
    outDir: 'dist',
    assetRollupOptions: {
      // Ensure assets are properly handled
    },
  },
  css: {
    postcss: {
      plugins: [],
    },
  },
})