import { defineConfig } from 'vite';
export default defineConfig({
  root:'frontend',test:{environment:'jsdom',setupFiles:['./src/test-setup.js']},build:{outDir:'../dist',emptyOutDir:true,assetsDir:'static'},
  server:{proxy:{'/api':'http://127.0.0.1:8000','/assets':'http://127.0.0.1:8000'}}
});
