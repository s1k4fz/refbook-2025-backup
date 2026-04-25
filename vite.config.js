import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// 让 Vite 在开发时以 src/renderer 为根目录，
// 并在构建时输出到 dist-renderer，配合 Electron 主进程
export default defineConfig({
  root: path.resolve(__dirname, 'src/renderer'),
  plugins: [
    vue(),
    // 自定义插件：服务 mafs-main 文件
    {
      name: 'serve-mafs-main',
      configureServer(server) {
        const fs = require('fs')
        const mafsMainPath = path.resolve(__dirname, 'mafs-main')
        
        server.middlewares.use('/mafs-main', (req, res, next) => {
          const filePath = path.join(mafsMainPath, req.url)
          
          if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
            res.setHeader('Access-Control-Allow-Origin', '*')
            res.setHeader('Access-Control-Allow-Methods', 'GET')
            res.setHeader('Access-Control-Allow-Headers', '*')
            
            if (filePath.endsWith('.js')) {
              res.setHeader('Content-Type', 'application/javascript')
            } else if (filePath.endsWith('.ts')) {
              res.setHeader('Content-Type', 'text/plain')
            }
            
            const content = fs.readFileSync(filePath)
            res.end(content)
          } else {
            next()
          }
        })
      }
    }
  ],
  server: {
    host: '127.0.0.1',
    port: 3000,
    strictPort: true,
    fs: {
      allow: ['..', '../..']
    }
  },
  base: './',
  build: {
    outDir: path.resolve(__dirname, 'dist-renderer'),
    emptyOutDir: true,
    sourcemap: true,
    rollupOptions: {
      external: ['react', 'react-dom']
    }
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src/renderer'),
      'mafs-local': path.resolve(__dirname, 'mafs-main/build/index.js'),
      // 样式：font.css 指向本地；core.css 使用包内版本（本地仓库无此文件）
      'mafs/font.css': path.resolve(__dirname, 'mafs-main/font.css'),
      // 强制所有导入解析到同一份 React/ReactDOM
      'react': path.resolve(__dirname, 'node_modules/react'),
      'react-dom': path.resolve(__dirname, 'node_modules/react-dom')
    },
    dedupe: ['react', 'react-dom']
  },
  optimizeDeps: {
    include: ['react', 'react-dom']
  }
})


