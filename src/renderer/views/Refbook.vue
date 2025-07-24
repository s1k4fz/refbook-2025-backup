<template>
  <div class="refbook">
    <!-- 左侧导航栏 -->
    <aside class="sidebar">
      <div class="sidebar-icon" :class="{ active: currentPage === 'dashboard' }" @click="$router.push('/')">
        <el-icon><DataLine /></el-icon>
      </div>
      <div class="sidebar-icon" :class="{ active: currentPage === 'refbook' }">
        <el-icon><Document /></el-icon>
      </div>
      <div class="sidebar-icon" :class="{ active: currentPage === 'teacherai' }" @click="$router.push('/teacherai')">
        <el-icon><Edit /></el-icon>
      </div>
      <div class="sidebar-icon" :class="{ active: currentPage === 'profile' }" @click="$router.push('/profile')">
        <el-icon><User /></el-icon>
      </div>
    </aside>

    <!-- 主内容区域 -->
    <main class="main-content">
      <header class="header">
        <h1 class="page-title">个性化参考书生成</h1>
        <p class="subtitle">通过多智能体协作，为您量身定制"参考书"级别的学习资料</p>
      </header>
      
      <div class="content">
        <div class="development-notice">
          <el-icon class="notice-icon"><Tools /></el-icon>
          <h2>功能开发中...</h2>
          <p>个性化参考书生成功能正在紧锣密鼓地开发中，敬请期待！</p>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
export default {
  name: 'Refbook',
  data() {
    return {
      currentPage: 'refbook'
    }
  }
}
</script>

<style scoped>
.refbook {
  display: flex;
  height: 100vh;
  background-color: #1C1C1E;
  color: #FFFFFF;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* 侧边栏样式 */
.sidebar {
  width: 60px;
  background-color: #1C1C1E;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 24px 0;
  gap: 16px;
  border-right: 1px solid #3A3A3C;
}

.sidebar-icon {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}

.sidebar-icon:hover {
  background-color: #2C2C2E;
}

.sidebar-icon.active {
  background-color: #2C2C2E;
}

.sidebar-icon.active::before {
  content: '';
  position: absolute;
  left: -8px;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 20px;
  background-color: #A2A2A2;
  border-radius: 2px;
}

.sidebar-icon .el-icon {
  font-size: 20px;
  color: #8E8E93;
}

.sidebar-icon.active .el-icon {
  color: #FFFFFF;
}

/* 主内容区域 */
.main-content {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
}

.header {
  margin-bottom: 32px;
}

.page-title {
  font-size: 28px;
  font-weight: bold;
  color: #FFFFFF;
  margin: 0 0 8px 0;
}

.subtitle {
  font-size: 15px;
  color: #8E8E93;
  margin: 0;
}

.content {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.development-notice {
  text-align: center;
  padding: 40px;
  background-color: #2C2C2E;
  border-radius: 12px;
  border: 1px solid #3A3A3C;
  max-width: 500px;
}

.notice-icon {
  font-size: 48px;
  color: #A2A2A2;
  margin-bottom: 16px;
}

.development-notice h2 {
  font-size: 22px;
  font-weight: bold;
  color: #FFFFFF;
  margin: 0 0 12px 0;
}

.development-notice p {
  font-size: 15px;
  color: #E5E5EA;
  margin: 0;
  line-height: 1.5;
}
</style> 