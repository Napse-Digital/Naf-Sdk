import { defineConfig, externalizeDepsPlugin } from 'electron-vite'
import react from '@vitejs/plugin-react'
import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
const rootDir = fileURLToPath(new URL('.', import.meta.url))

export default defineConfig({
  main: {
    plugins: [externalizeDepsPlugin()],
    build: {
      rollupOptions: {
        input: { index: resolve(rootDir, 'src/main/index.ts') }
      }
    }
  },
  preload: {
    plugins: [externalizeDepsPlugin()],
    build: {
      rollupOptions: {
        input: { index: resolve(rootDir, 'src/preload/index.ts') }
      }
    }
  },
  renderer: {
    root: resolve(rootDir, 'src/renderer'),
    plugins: [react()],
    resolve: {
      alias: {
        '@': resolve(rootDir, 'src/renderer/src')
      }
    },
    build: {
      rollupOptions: {
        input: resolve(rootDir, 'src/renderer/index.html')
      }
    }
  }
})
