<template>
  <div id="app">
    <!-- 应用主体区域 -->
    <router-view />
  </div>
</template>

<script>
export default {
  name: 'App',
  mounted() {
    console.log('Refbook 应用已启动!')
  }
}
</script>

<style>
/* 全局样式 */
html, body {
  margin: 0;
  padding: 0;
  background: transparent;
  overflow: hidden;
}

#app {
  height: 100vh;
  width: 100vw;
  display: flex;
  flex-direction: column;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  background: #1C1C1E;
}

/* Element Plus样式覆盖 */
.el-button {
  border-radius: 6px;
}

.el-card {
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: #2C2C2E;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb {
  background: #3A3A3C;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #4A4A4C;
}
</style> 