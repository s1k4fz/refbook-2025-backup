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
        <div class="page-title">仪表盘</div>
      </header>
      
      <!-- 欢迎区域 -->
      <div class="welcome-section">
        <h2 class="welcome-title" id="greetingText">{{ greeting }}</h2>
        <!-- 右键可打开分类菜单 -->
        <div class="welcome-subtitle" id="hitokoto" @click="fetchHitokoto" @contextmenu.prevent="openHitokotoMenu($event)" style="opacity: 1;">
          <div class="hitokoto-content">
            {{ hitokotoText }}
          </div>
        </div>
      </div>

      <!-- 内容布局 -->
      <div class="content-layout">
        <!-- 左列 -->
        <div class="left-column">
          <!-- 今日计划卡片 -->
          <div class="card plan-card-wrapper">
            <div class="card-header">
              <div class="card-title-section">
                <el-icon class="card-icon"><Calendar /></el-icon>
                <h2 class="card-title">今日计划</h2>
              </div>
              <div class="card-stats">
                <span class="progress-text">2/5 完成</span>
                <div class="progress-ring">
                  <svg width="24" height="24" viewBox="0 0 24 24">
                    <circle cx="12" cy="12" r="10" stroke="#2C2C2E" stroke-width="2" fill="none"/>
                    <circle cx="12" cy="12" r="10" stroke="#007AFF" stroke-width="2" fill="none"
                            stroke-dasharray="25.1" stroke-dashoffset="15.1" stroke-linecap="round"
                            transform="rotate(-90 12 12)"/>
                  </svg>
                </div>
              </div>
            </div>
            
            <div class="plan-content">
              <!-- 当前学习计划 -->
              <div class="current-plan">
                <div class="plan-header">
                  <div class="plan-info">
                    <span class="plan-name">Web3学习规划</span>
                    <span class="plan-status active">进行中</span>
                  </div>
                  <span class="plan-day">第1天 / 共15天</span>
                </div>
                
                <!-- 今日任务列表 -->
                <div class="today-tasks">
                  <div class="task-item completed">
                    <div class="task-checkbox checked">
                      <el-icon><Check /></el-icon>
                    </div>
                    <div class="task-content">
                      <span class="task-title">阅读：区块链基础概念</span>
                      <span class="task-meta">30分钟 • 已完成</span>
                    </div>
                  </div>
                  
                  <div class="task-item completed">
                    <div class="task-checkbox checked">
                      <el-icon><Check /></el-icon>
                    </div>
                    <div class="task-content">
                      <span class="task-title">练习：理解关键概念</span>
                      <span class="task-meta">15分钟 • 已完成</span>
                    </div>
                  </div>
                  
                  <div class="task-item">
                    <div class="task-checkbox"></div>
                    <div class="task-content">
                      <span class="task-title">观看：去中心化原理视频</span>
                      <span class="task-meta">20分钟 • 待完成</span>
                    </div>
                  </div>
                  
                  <div class="task-item">
                    <div class="task-checkbox"></div>
                    <div class="task-content">
                      <span class="task-title">总结：今日学习要点</span>
                      <span class="task-meta">10分钟 • 待完成</span>
                    </div>
                  </div>
                  
                  <div class="task-item">
                    <div class="task-checkbox"></div>
                    <div class="task-content">
                      <span class="task-title">预习：明日学习内容</span>
                      <span class="task-meta">5分钟 • 待完成</span>
                    </div>
                  </div>
                </div>
                
                <!-- 底部操作 -->
                <div class="plan-actions">
                  <button class="action-btn primary">继续学习</button>
                  <button class="action-btn secondary">查看详情</button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 右列 -->
        <div class="right-column">
          <!-- 个人参考书卡片 -->
          <div class="card reference-card-wrapper">
            <div class="card-header">
              <div class="card-title-section">
                <el-icon class="card-icon"><Document /></el-icon>
                <h2 class="card-title">个人参考书</h2>
              </div>
              <div class="card-actions">
                <button class="icon-btn">
                  <el-icon><Plus /></el-icon>
                </button>
                <button class="icon-btn">
                  <el-icon><Setting /></el-icon>
                </button>
              </div>
            </div>
            
            <div class="reference-content">
              <!-- Web3快捷入门 -->
              <div class="reference-book">
                <div class="book-header">
                  <div class="book-info">
                    <h3 class="book-title">Web3快捷入门</h3>
                    <div class="book-meta">
                      <span class="chapter-count">共12章</span>
                      <span class="reading-progress">已读 3章</span>
                      <span class="difficulty easy">入门级</span>
                    </div>
                  </div>
                  <div class="book-progress">
                    <div class="progress-bar">
                      <div class="progress-fill" style="width: 25%"></div>
                    </div>
                    <span class="progress-percent">25%</span>
                  </div>
                </div>
                
                <div class="chapter-item current">
                  <div class="chapter-marker"></div>
                  <div class="chapter-content">
                    <div class="chapter-header">
                      <span class="chapter-question">什么是区块链？</span>
                      <span class="chapter-tag current">第4章 • 当前</span>
                    </div>
                    <p class="chapter-text">
                      区块链是一种去中心化的账本技术，通过链式结构记录数据，确保信息公开透明、不可篡改，实现无需中介的可信协作与价值传递。
                    </p>
                    <div class="chapter-actions">
                      <span class="reading-time">
                        <el-icon><Clock /></el-icon>
                        预计阅读时间：8分钟
                      </span>
                      <button class="continue-reading">继续阅读</button>
                    </div>
                  </div>
                </div>
              </div>

              <div class="book-divider"></div>

              <!-- 金融学快速入门 -->
              <div class="reference-book">
                <div class="book-header">
                  <div class="book-info">
                    <h3 class="book-title">金融学快速入门</h3>
                    <div class="book-meta">
                      <span class="chapter-count">共20章</span>
                      <span class="reading-progress">已读 8章</span>
                      <span class="difficulty medium">进阶级</span>
                    </div>
                  </div>
                  <div class="book-progress">
                    <div class="progress-bar">
                      <div class="progress-fill" style="width: 40%"></div>
                    </div>
                    <span class="progress-percent">40%</span>
                  </div>
                </div>
                
                <div class="chapter-item">
                  <div class="chapter-marker completed"></div>
                  <div class="chapter-content">
                    <div class="chapter-header">
                      <span class="chapter-question">量化宽松是什么？</span>
                      <span class="chapter-tag completed">第8章 • 已完成</span>
                    </div>
                    <p class="chapter-text">
                      量化宽松主要是指中央银行通过购买国债等中长期债券，增加基础货币供给，向市场投入大量流动性资金的货币政策。
                    </p>
                    <div class="chapter-actions">
                      <span class="reading-time">
                        <el-icon><Clock /></el-icon>
                        已完成 • 用时12分钟
                      </span>
                      <button class="review-btn">复习笔记</button>
                    </div>
                  </div>
                </div>
              </div>
              
              <!-- 快速访问 -->
              <div class="quick-access">
                <div class="quick-title">快速访问</div>
                <div class="quick-items">
                  <div class="quick-item">
                    <el-icon><Star /></el-icon>
                    <span>我的收藏</span>
                  </div>
                  <div class="quick-item">
                    <el-icon><Tickets /></el-icon>
                    <span>学习笔记</span>
                  </div>
                  <div class="quick-item">
                    <el-icon><TrendCharts /></el-icon>
                    <span>学习统计</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
    
    <!-- 一言分类选择菜单 -->
    <teleport to="body">
      <div v-if="hitokotoMenu.open" class="hitokoto-menu" :style="{ top: hitokotoMenu.y + 'px', left: hitokotoMenu.x + 'px' }" @click.self="closeHitokotoMenu">
        <div class="hitokoto-menu-title">一言分类</div>
        <div 
          class="hitokoto-menu-item" 
          v-for="cat in hitokotoCategoriesAll" 
          :key="cat.code" 
          @click.stop="toggleHitokotoCategory(cat.code)"
          :class="{'hitokoto-menu-item-active': selectedHitokotoCategories.includes(cat.code)}"
        >
          <span class="hitokoto-menu-item-name">{{ cat.name }}</span>
          <div class="hitokoto-switch">
            <div class="hitokoto-switch-slider" :class="{'active': selectedHitokotoCategories.includes(cat.code)}"></div>
          </div>
        </div>
      </div>
    </teleport>
  </div>
</template>

<script>
import { reactive, ref, onMounted, computed } from 'vue'

export default {
  name: 'Dashboard',
  setup() {
    const currentPage = ref('dashboard')
    const hitokotoText = ref('每一天都是新的开始')
    
    // 所有分类列表
    const hitokotoCategoriesAll = [
      { code: 'a', name: '动画' },
      { code: 'b', name: '漫画' },
      { code: 'c', name: '游戏' },
      { code: 'd', name: '文学' },
      { code: 'e', name: '原创' },
      { code: 'f', name: '来自网络' },
      { code: 'g', name: '其他' },
      { code: 'h', name: '影视' },
      { code: 'i', name: '诗词' },
      { code: 'j', name: '网易云' },
      { code: 'k', name: '哲学' },
      { code: 'l', name: '抖机灵' }
    ]

    // 已选分类
    const selectedHitokotoCategories = ref(['i', 'd', 'k'])

    // 右键菜单状态
    const hitokotoMenu = reactive({ open: false, x: 0, y: 0 })

    // 初始化分类
    const initHitokotoCategories = () => {
      const saved = localStorage.getItem('hitokotoCategories')
      if (saved) {
        try {
          selectedHitokotoCategories.value = JSON.parse(saved)
        } catch (_) {
          selectedHitokotoCategories.value = ['i', 'd', 'k']
        }
      } else {
        selectedHitokotoCategories.value = ['i', 'd', 'k']
      }
    }

    // 获取一言
    let lastFetchTime = 0
    let fetchInProgress = false
    
    const fetchHitokoto = () => {
      // 检查是否正在请求中
      if (fetchInProgress) {
        return
      }
      
      // 检查时间间隔是否足够
      const currentTime = Date.now()
      if (currentTime - lastFetchTime < 500) { // 0.5秒间隔限制
        console.log('请求过于频繁，请稍后再试')
        return
      }
      
      // 更新最后请求时间
      lastFetchTime = currentTime
      // 设置请求进行中标志
      fetchInProgress = true
      
      // 添加随机参数避免缓存
      const timestamp = currentTime
      const randomParam = Math.floor(Math.random() * 1000000)
      
      // 根据用户选择拼接分类参数
      const categoryParam = selectedHitokotoCategories.value.length
        ? selectedHitokotoCategories.value.map(c => `c=${c}`).join('&')
        : 'c=i'
      
      // 请求API
      const url = `https://v1.hitokoto.cn/?encode=json&${categoryParam}&t=${timestamp}-${randomParam}`
      fetch(url)
        .then(response => {
          if (!response.ok) {
            throw new Error('网络请求失败')
          }
          return response.json()
        })
        .then(data => {
          // 短暂延迟后更新内容
          setTimeout(() => {
            if (data.from || data.from_who) {
              hitokotoText.value = `${data.hitokoto} ——${data.from || ''}${(data.from && data.from_who) ? ' - ' : ''}${data.from_who || ''}`
            } else {
              hitokotoText.value = data.hitokoto
            }
          }, 300)
        })
        .catch(err => {
          console.error('获取一言失败，尝试使用备用API:', err)
          
          // 尝试使用备用API
          fetch(`https://international.v1.hitokoto.cn/?encode=json&c=i&c=d&c=k&t=${timestamp}-${randomParam}`)
            .then(response => {
              if (!response.ok) {
                throw new Error('备用API请求失败')
              }
              return response.json()
            })
            .then(data => {
              setTimeout(() => {
                if (data.from || data.from_who) {
                  hitokotoText.value = `${data.hitokoto} ——${data.from || ''}${(data.from && data.from_who) ? ' - ' : ''}${data.from_who || ''}`
                } else {
                  hitokotoText.value = data.hitokoto
                }
              }, 300)
            })
            .catch(backupErr => {
              // 所有方法都失败，使用默认文本
              console.error('备用API也失败，使用默认文本:', backupErr)
              setTimeout(() => {
                hitokotoText.value = '每一天都是新的开始'
              }, 300)
            })
        })
        .finally(() => {
          // 无论成功失败，都重置请求状态
          fetchInProgress = false
        })
    }

    // 打开菜单
    const openHitokotoMenu = (e) => {
      hitokotoMenu.x = e.pageX
      hitokotoMenu.y = e.pageY
      hitokotoMenu.open = true
      document.addEventListener('click', closeHitokotoMenuOnce)
    }

    // 关闭菜单
    const closeHitokotoMenu = () => {
      hitokotoMenu.open = false
    }

    // 单次关闭帮助函数
    const closeHitokotoMenuOnce = () => {
      closeHitokotoMenu()
      document.removeEventListener('click', closeHitokotoMenuOnce)
    }

    // 切换分类
    const toggleHitokotoCategory = (code) => {
      const idx = selectedHitokotoCategories.value.indexOf(code)
      if (idx > -1) {
        selectedHitokotoCategories.value.splice(idx, 1)
      } else {
        selectedHitokotoCategories.value.push(code)
      }
      localStorage.setItem('hitokotoCategories', JSON.stringify(selectedHitokotoCategories.value))
    }

    const greeting = computed(() => {
      const hour = new Date().getHours()
      const userName = "脾酪氨酸激酶"
      let greeting = ''
      
      if (hour < 6) {
        greeting = '凌晨好'
      } else if (hour < 9) {
        greeting = '早上好'
      } else if (hour < 12) {
        greeting = '上午好'
      } else if (hour < 14) {
        greeting = '中午好'
      } else if (hour < 17) {
        greeting = '下午好'
      } else if (hour < 19) {
        greeting = '傍晚好'
      } else {
        greeting = '晚上好'
      }
      
      return `${greeting}，${userName}`
    })

    onMounted(() => {
      initHitokotoCategories()
      // 初始获取一言
      fetchHitokoto()
    })

    return {
      currentPage,
      greeting,
      hitokotoText,
      hitokotoCategoriesAll,
      selectedHitokotoCategories,
      hitokotoMenu,
      fetchHitokoto,
      openHitokotoMenu,
      closeHitokotoMenu,
      toggleHitokotoCategory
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
  background-color: #007AFF;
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
  padding: 16px 20px; /* 减少左右内边距 */
  overflow-y: auto;
  background-color: #1C1C1E;
  border-top-right-radius: 12px;
  border-bottom-right-radius: 12px;
}

/* 头部样式 */
.header {
  padding: 6px 0 8px 0;
  margin-bottom: 8px;
  margin-top: 8px;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0;
}

/* 欢迎区域样式 */
.welcome-section {
  margin-bottom: 16px;
}

.welcome-title {
  font-size: 22px;
  font-weight: 600;
  margin-bottom: 6px;
  color: #FFFFFF;
  margin: 0 0 6px 0;
}

.welcome-subtitle {
  font-size: 14px;
  color: #8E8E93;
  cursor: pointer;
  transition: opacity 0.5s ease, transform 0.3s ease, color 0.3s ease, box-shadow 0.3s ease, background-color 0.3s ease;
  position: relative;
  display: inline-block;
  padding: 2px 6px;
  border-radius: 8px;
  margin-left: 0px;
}

.welcome-subtitle:hover {
  transform: scale(1.02);
  color: #A2A2A2;
  background-color: rgba(162, 162, 162, 0.05);
  box-shadow: 0 2px 6px rgba(162, 162, 162, 0.08);
}

.welcome-subtitle:active {
  transform: scale(0.98);
  box-shadow: 0 1px 3px rgba(162, 162, 162, 0.1);
}

/* 恢复默认状态下的呼吸效果 */
.hitokoto-content {
  animation: pulse 2.5s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0% { opacity: 0.6; }
  50% { opacity: 1; }
  100% { opacity: 0.6; }
}

/* 内容布局 - 优化间距 */
.content-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px; /* 减少卡片间距 */
  margin: 0 auto;
  margin-top: 8px;
  max-width: 100%; /* 移除最大宽度限制 */
}

/* 卡片基础样式 - 重新设计 */
.card {
  background: linear-gradient(145deg, #2C2C2E 0%, #242426 100%);
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(20px);
  transition: all 0.3s ease;
  overflow: hidden;
  position: relative;
}

.card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
}

.card:hover {
  border-color: rgba(0, 122, 255, 0.3);
  transform: translateY(-2px);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}

/* 卡片头部统一样式 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 20px 16px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.card-title-section {
  display: flex;
  align-items: center;
  gap: 10px;
}

.card-icon {
  width: 20px;
  height: 20px;
  color: #007AFF;
}

.card-title {
  font-size: 18px;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0;
}

/* 计划卡片特殊样式 */
.plan-card-wrapper {
  background: linear-gradient(145deg, #1E3A8A 0%, #1E40AF 50%, #2563EB 100%);
}

.plan-card-wrapper .card-title {
  color: #FFFFFF;
}

.plan-card-wrapper .card-icon {
  color: #93C5FD;
}

.card-stats {
  display: flex;
  align-items: center;
  gap: 8px;
}

.progress-text {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.8);
}

.progress-ring svg {
  transform: rotate(-90deg);
}

.progress-ring circle:last-child {
  stroke: #93C5FD;
}

/* 今日计划内容 */
.plan-content {
  padding: 20px;
}

.current-plan {
  background: rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 16px;
  backdrop-filter: blur(10px);
}

.plan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.plan-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.plan-name {
  font-size: 16px;
  font-weight: 600;
  color: #FFFFFF;
}

.plan-status {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 500;
}

.plan-status.active {
  background: rgba(34, 197, 94, 0.2);
  color: #4ADE80;
}

.plan-day {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
}

/* 任务列表 */
.today-tasks {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 20px;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  transition: all 0.2s ease;
}

.task-item:hover {
  background: rgba(255, 255, 255, 0.1);
}

.task-item.completed {
  opacity: 0.7;
}

.task-checkbox {
  width: 20px;
  height: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.2s ease;
}

.task-checkbox.checked {
  background: #4ADE80;
  border-color: #4ADE80;
  color: #FFFFFF;
}

.task-content {
  flex: 1;
  min-width: 0;
}

.task-title {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #FFFFFF;
  margin-bottom: 2px;
}

.task-item.completed .task-title {
  text-decoration: line-through;
  color: rgba(255, 255, 255, 0.6);
}

.task-meta {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
}

/* 计划操作按钮 */
.plan-actions {
  display: flex;
  gap: 12px;
}

.action-btn {
  padding: 10px 16px;
  border-radius: 8px;
  border: none;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn.primary {
  background: #FFFFFF;
  color: #1E40AF;
}

.action-btn.primary:hover {
  background: #F1F5F9;
  transform: translateY(-1px);
}

.action-btn.secondary {
  background: rgba(255, 255, 255, 0.1);
  color: #FFFFFF;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.action-btn.secondary:hover {
  background: rgba(255, 255, 255, 0.2);
}

/* 参考书卡片样式 */
.reference-card-wrapper {
  background: linear-gradient(145deg, #2C2C2E 0%, #242426 100%);
}

.card-actions {
  display: flex;
  gap: 8px;
}

.icon-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
  color: #8E8E93;
}

.icon-btn:hover {
  background: rgba(255, 255, 255, 0.15);
  color: #FFFFFF;
}

/* 参考书内容 */
.reference-content {
  padding: 20px;
}

.reference-book {
  margin-bottom: 24px;
}

.book-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.book-info {
  flex: 1;
}

.book-title {
  font-size: 16px;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0 0 8px 0;
}

.book-meta {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.chapter-count, .reading-progress {
  font-size: 12px;
  color: #8E8E93;
}

.difficulty {
  padding: 2px 6px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 500;
}

.difficulty.easy {
  background: rgba(34, 197, 94, 0.15);
  color: #4ADE80;
}

.difficulty.medium {
  background: rgba(251, 191, 36, 0.15);
  color: #FCD34D;
}

.book-progress {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
  min-width: 60px;
}

.progress-bar {
  width: 60px;
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #007AFF, #5AC8FA);
  border-radius: 2px;
  transition: width 0.3s ease;
}

.progress-percent {
  font-size: 11px;
  color: #8E8E93;
}

/* 章节项目 */
.chapter-item {
  display: flex;
  gap: 12px;
  padding: 16px;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.06);
  transition: all 0.2s ease;
}

.chapter-item:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(0, 122, 255, 0.3);
}

.chapter-item.current {
  border-color: rgba(0, 122, 255, 0.5);
  background: rgba(0, 122, 255, 0.05);
}

.chapter-marker {
  width: 4px;
  height: 20px;
  background: #8E8E93;
  border-radius: 2px;
  flex-shrink: 0;
  margin-top: 2px;
}

.chapter-item.current .chapter-marker {
  background: #007AFF;
}

.chapter-item .chapter-marker.completed {
  background: #4ADE80;
}

.chapter-content {
  flex: 1;
}

.chapter-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
  gap: 12px;
}

.chapter-question {
  font-size: 15px;
  font-weight: 600;
  color: #FFFFFF;
  flex: 1;
}

.chapter-tag {
  padding: 4px 8px;
  border-radius: 6px;
  font-size: 11px;
  font-weight: 500;
  white-space: nowrap;
}

.chapter-tag.current {
  background: rgba(0, 122, 255, 0.2);
  color: #5AC8FA;
}

.chapter-tag.completed {
  background: rgba(34, 197, 94, 0.2);
  color: #4ADE80;
}

.chapter-text {
  font-size: 13px;
  color: #E5E5EA;
  line-height: 1.5;
  margin: 0 0 12px 0;
}

.chapter-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.reading-time {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #8E8E93;
}

.continue-reading, .review-btn {
  padding: 6px 12px;
  border: none;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.continue-reading {
  background: #007AFF;
  color: #FFFFFF;
}

.continue-reading:hover {
  background: #0056CC;
}

.review-btn {
  background: rgba(255, 255, 255, 0.08);
  color: #FFFFFF;
  border: 1px solid rgba(255, 255, 255, 0.15);
}

.review-btn:hover {
  background: rgba(255, 255, 255, 0.15);
}

/* 分割线 */
.book-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
  margin: 20px 0;
}

/* 快速访问 */
.quick-access {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.quick-title {
  font-size: 14px;
  font-weight: 600;
  color: #FFFFFF;
  margin-bottom: 12px;
}

.quick-items {
  display: flex;
  gap: 8px;
}

.quick-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 12px 8px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.quick-item:hover {
  background: rgba(255, 255, 255, 0.1);
  transform: translateY(-1px);
}

.quick-item .el-icon {
  font-size: 18px;
  color: #007AFF;
}

.quick-item span {
  font-size: 11px;
  color: #E5E5EA;
  text-align: center;
}

/* 一言分类菜单样式 */
.hitokoto-menu {
  position: absolute;
  background-color: #2C2C2E;
  border-radius: 12px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2), 0 1px 6px rgba(0, 0, 0, 0.15);
  padding: 8px 0;
  z-index: 12000;
  min-width: 140px;
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.06);
  overflow: hidden;
  transform-origin: top left;
  animation: hitokoto-menu-in 0.2s cubic-bezier(0.2, 0, 0.13, 1.5);
  max-height: 320px;
  overflow-y: auto;
  scrollbar-width: thin;
  color: #e0e0e0;
}

.hitokoto-menu::-webkit-scrollbar {
  width: 4px;
}

.hitokoto-menu::-webkit-scrollbar-thumb {
  background: rgba(162, 162, 162, 0.2);
  border-radius: 4px;
}

.hitokoto-menu::-webkit-scrollbar-thumb:hover {
  background: rgba(162, 162, 162, 0.4);
}

@keyframes hitokoto-menu-in {
  from { 
    opacity: 0;
    transform: scale(0.9);
  }
  to { 
    opacity: 1;
    transform: scale(1);
  }
}

.hitokoto-menu-title {
  font-size: 12px;
  color: #8E8E93;
  padding: 6px 12px;
  margin-bottom: 2px;
  font-weight: 500;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.hitokoto-menu-item {
  display: flex;
  justify-content: space-between;
  align-items: center; 
  font-size: 13px;
  padding: 8px 14px;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
  border-radius: 0;
}

.hitokoto-menu-item:hover {
  background: rgba(162, 162, 162, 0.12);
}

.hitokoto-menu-item-active {
  color: #007AFF;
  font-weight: 500;
}

.hitokoto-menu-item-name {
  margin-right: 12px;
}

/* 现代开关样式 */
.hitokoto-switch {
  position: relative;
  width: 28px;
  height: 16px;
  background-color: rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  transition: background-color 0.2s ease;
  flex-shrink: 0;
}

.hitokoto-menu-item-active .hitokoto-switch {
  background-color: rgba(0, 122, 255, 0.7);
}

.hitokoto-switch-slider {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 12px;
  height: 12px;
  background-color: #e0e0e0;
  border-radius: 50%;
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.hitokoto-switch-slider.active {
  transform: translateX(12px);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .content-layout {
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }
}

@media (max-width: 768px) {
  .content-layout {
    grid-template-columns: 1fr;
  }
  
  .main-content {
    padding: 16px;
  }
}
</style> 