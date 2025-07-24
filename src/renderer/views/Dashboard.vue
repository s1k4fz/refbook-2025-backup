<template>
  <div class="dashboard">
    <!-- 左侧导航栏 -->
    <aside class="sidebar">
      <div class="sidebar-icon" :class="{ active: currentPage === 'dashboard' }">
        <el-icon><DataLine /></el-icon>
      </div>
      <div class="sidebar-icon" :class="{ active: currentPage === 'refbook' }" @click="$router.push('/refbook')">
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
      <!-- 头部区域 -->
      <header class="header">
        <div class="header-left">
          <h1 class="page-title">仪表盘</h1>
          <p class="greeting">{{ greeting }}</p>
          <p class="subtitle">一个人的自身越是丰富，就越难忍受世俗的安排</p>
        </div>
      </header>

      <!-- 内容布局 -->
      <div class="content-layout">
        <!-- 左列 -->
        <div class="left-column">
          <!-- 今日计划卡片 -->
          <div class="card">
            <h2 class="card-title">今日计划</h2>
            <div class="plan-card">
              <div class="plan-header">
                <el-icon class="plan-icon"><Calendar /></el-icon>
                <span class="plan-name">Web3学习规划</span>
              </div>
              <div class="plan-content">
                <div class="day-section">
                  <div class="day-header">
                    <el-icon><Clock /></el-icon>
                    <span>第一天</span>
                  </div>
                  <ul class="task-list">
                    <li>
                      <span class="task-label">阅读：</span>
                      <span class="task-content">区块基础</span>
                    </li>
                    <li>
                      <span class="task-label">任务：</span>
                      <span class="task-content">理解关键概念</span>
                    </li>
                    <li>
                      <span class="task-label">时间建议：</span>
                      <span class="task-content">30分钟阅读+15分钟任务</span>
                    </li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 右列 -->
        <div class="right-column">
          <!-- 个人参考书卡片 -->
          <div class="card">
            <h2 class="card-title">个人参考书</h2>
            
            <!-- Web3快捷入门 -->
            <div class="reference-book">
              <h3 class="book-title">Web3快捷入门</h3>
              <div class="chapter-item">
                <div class="chapter-header">
                  <span class="chapter-question">什么是区块链？</span>
                  <span class="chapter-tag">第一章</span>
                </div>
                <p class="chapter-content">
                  区块链是一种去中心化的账本技术，通过链式结构记录数据，确保信息公开透明、不可篡改，实现无需中介的可信协作与价值传递。
                </p>
              </div>
            </div>

            <div class="divider"></div>

            <!-- 金融学快速入门 -->
            <div class="reference-book">
              <h3 class="book-title">金融学快速入门</h3>
              <div class="chapter-item">
                <div class="chapter-header">
                  <span class="chapter-question">量化宽松是什么？</span>
                  <span class="chapter-tag">第八章</span>
                </div>
                <p class="chapter-content">
                  量化宽松主要是指中央银行通过购买国债等中长期债券，增加基础货币供给，向市场投入大量流动性资金的货币政策...
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
export default {
  name: 'Dashboard',
  data() {
    return {
      currentPage: 'dashboard'
    }
  },
  computed: {
    greeting() {
      const hour = new Date().getHours()
      if (hour < 12) return '晚上好，脾酪氨酸激酶'
      if (hour < 18) return '下午好，脾酪氨酸激酶'
      return '晚上好，脾酪氨酸激酶'
    }
  }
}
</script>

<style scoped>
.dashboard {
  display: flex;
  height: 100vh;
  background-color: #1C1C1E;
  color: #FFFFFF;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  border-radius: 12px;
  overflow: hidden;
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
  border-top-left-radius: 12px;
  border-bottom-left-radius: 12px;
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
  background-color: #1C1C1E;
  border-top-right-radius: 12px;
  border-bottom-right-radius: 12px;
}

/* 头部样式 */
.header {
  margin-bottom: 32px;
  margin-top: 40px;
}

.page-title {
  font-size: 28px;
  font-weight: bold;
  color: #FFFFFF;
  margin: 0 0 8px 0;
}

.greeting {
  font-size: 22px;
  font-weight: bold;
  color: #FFFFFF;
  margin: 0 0 8px 0;
}

.subtitle {
  font-size: 15px;
  color: #8E8E93;
  margin: 0;
}



/* 内容布局 */
.content-layout {
  display: grid;
  grid-template-columns: 45% 35%;
  gap: 24px;
  max-width: 1000px;
}

/* 卡片样式 */
.card {
  background-color: #2C2C2E;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #3A3A3C;
}

.card-title {
  font-size: 22px;
  font-weight: bold;
  color: #FFFFFF;
  margin: 0 0 20px 0;
}

/* 计划卡片样式 */
.plan-card {
  background-color: #1C1C1E;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #3A3A3C;
}

.plan-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.plan-icon {
  font-size: 20px;
  color: #A2A2A2;
}

.plan-name {
  font-size: 17px;
  font-weight: 600;
  color: #FFFFFF;
}

.day-section {
  border-radius: 8px;
  padding: 16px;
  background-color: #2C2C2E;
  border: 1px solid #3A3A3C;
}

.day-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.day-header .el-icon {
  font-size: 16px;
  color: #A2A2A2;
}

.day-header span {
  font-size: 15px;
  font-weight: 600;
  color: #FFFFFF;
}

.task-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.task-list li {
  display: flex;
  gap: 8px;
}

.task-label {
  font-size: 13px;
  color: #8E8E93;
  min-width: 60px;
}

.task-content {
  font-size: 13px;
  color: #E5E5EA;
}

/* 参考书样式 */
.reference-book {
  margin-bottom: 24px;
}

.book-title {
  font-size: 17px;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0 0 16px 0;
}

.chapter-item {
  padding: 0;
}

.chapter-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.chapter-question {
  font-size: 15px;
  font-weight: 600;
  color: #FFFFFF;
}

.chapter-tag {
  background-color: #2C2C2E;
  color: #8E8E93;
  font-size: 13px;
  padding: 4px 8px;
  border-radius: 6px;
  border: 1px solid #4A4A4C;
}

.chapter-content {
  font-size: 13px;
  color: #E5E5EA;
  line-height: 1.5;
  margin: 0;
}

/* 分割线 */
.divider {
  height: 1px;
  background-color: #3A3A3C;
  margin: 24px 0;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .content-layout {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .main-content {
    padding: 16px;
  }
}
</style> 