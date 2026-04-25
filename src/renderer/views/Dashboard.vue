<template>
  <div class="dashboard">
    <!-- 窗口控制组件 -->
    <WindowControls />
    
    <!-- 左侧导航栏 -->
    <aside class="sidebar">
      <!-- 上部区域：头像和导航按钮 -->
      <div class="sidebar-top">
        <!-- 用户头像 -->
        <div class="user-avatar">
          <div class="avatar-circle">
            <el-icon><User /></el-icon>
          </div>
        </div>
        
        <!-- 主要导航按钮 -->
        <div class="nav-buttons-main">
          <div class="sidebar-icon" :class="{ active: currentPage === 'dashboard' }">
            <el-icon><DataLine /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'refbook' }" @click="$router.push('/refbook')">
            <el-icon><Document /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'bookshelf' }" @click="$router.push('/bookshelf')">
            <el-icon><CollectionTag /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'teacherai' }" @click="$router.push('/teacherai')">
            <el-icon><Edit /></el-icon>
          </div>
        </div>
      </div>
      
      <!-- 底部用户资料按钮 -->
      <div class="nav-buttons-bottom">
        <div class="sidebar-icon" :class="{ active: currentPage === 'profile' }" @click="$router.push('/profile')">
          <el-icon><Setting /></el-icon>
        </div>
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
        <div class="welcome-subtitle" id="hitokoto" @click="fetchHitokoto" @contextmenu.prevent="openHitokotoMenu" style="opacity: 1;">
          <div class="hitokoto-content">
            {{ hitokotoText }}
          </div>
        </div>
      </div>

      <!-- 内容布局 -->
      <div class="content-layout">
        <!-- 左列 -->
        <div class="left-column" ref="leftColumn">
          <!-- 今日计划卡片 -->
          <div class="card today-plan-card">
            <div class="card-header">
              <h2 class="card-title">今日计划</h2>
              <div class="progress-indicator">
                <span class="progress-text">进度 1/3</span>
                <div class="progress-bar">
                  <div class="progress-fill" style="width: 33%"></div>
                </div>
              </div>
            </div>
            <!-- 精简后的卡片主体 -->
            <div class="plan-card">
              <!-- 单行元信息：图标 · 计划名称 · 时长 · 状态 -->
              <div class="plan-header-inline">
                <el-icon class="plan-icon"><Calendar /></el-icon>
                <span class="plan-name">Web3学习规划</span>
                <span class="plan-duration">预计 45分钟</span>
                <span class="status-badge in-progress">进行中</span>
              </div>
              <!-- 正文内容区域 -->
              <div class="plan-content-area">
                <div class="day-title-section">
                  <el-icon class="day-icon"><Clock /></el-icon>
                  <span class="day-title">第一天</span>
                </div>
                <div class="task-line">• 阅读：区块基础</div>
                <div class="task-line">• 任务：理解关键概念</div>
                <div class="task-line">• 时间建议：30分钟阅读+15分钟任务</div>
              </div>
            </div>
          </div>
          
          <!-- 两个正方形卡片 -->
          <div class="square-cards-row">
            <!-- 参考书生成模块卡片 -->
            <div class="card square-card refbook-card">
              <div class="square-card-content">
                <div class="module-header">
                  <el-icon class="module-icon"><Document /></el-icon>
                  <h3 class="square-card-title">参考书生成</h3>
                </div>
                <div class="module-description">
                  基于多智能体协作<br/>生成个性化学习资料
                </div>
                <div class="module-action">
                  <button class="module-btn" @click="$router.push('/refbook')">
                    <el-icon><Document /></el-icon>
                    <span>创建参考书</span>
                  </button>
                </div>
              </div>
            </div>
            
            <!-- AI智能解题模块卡片 -->
            <div class="card square-card teacherai-card">
              <div class="square-card-content">
                <div class="module-header">
                  <el-icon class="module-icon"><Edit /></el-icon>
                  <h3 class="square-card-title">AI智能解题</h3>
                </div>
                <div class="module-description">
                  多轮审校机制<br/>确保高准确度讲解
                </div>
                <div class="module-action">
                  <button class="module-btn" @click="$router.push('/teacherai')">
                    <el-icon><Edit /></el-icon>
                    <span>拍照解题</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 右列 -->
        <div class="right-column">
          <!-- 个人参考书卡片 -->
          <div class="card" ref="rightCard">
            <div class="card-header">
              <h2 class="card-title">个人参考书</h2>
              <div class="books-count">2本在读</div>
            </div>
            
            <!-- 可滚动内容区域 -->
            <div class="card-content">
              <!-- Web3快捷入门 -->
              <div class="reference-book">
                <div class="book-header">
                  <div class="book-meta">
                    <el-icon class="book-icon"><Document /></el-icon>
                    <div class="book-info">
                      <h3 class="book-title">Web3快捷入门</h3>
                      <span class="book-stats">8章节 · 已读 1/8</span>
                    </div>
                  </div>
                  <div class="book-progress">
                    <div class="circular-progress">
                      <svg width="32" height="32">
                        <circle cx="16" cy="16" r="14" stroke="#3A3A3C" stroke-width="2" fill="none"></circle>
                        <circle cx="16" cy="16" r="14" stroke="#A2A2A2" stroke-width="2" fill="none" 
                          stroke-dasharray="87.9" stroke-dashoffset="75.2" transform="rotate(-90 16 16)"></circle>
                      </svg>
                      <span class="progress-percent">12%</span>
                    </div>
                  </div>
                </div>
                <div class="chapter-item">
                  <div class="chapter-header">
                    <span class="chapter-question">什么是区块链？</span>
                    <span class="chapter-tag current">第一章</span>
                  </div>
                  <p class="chapter-content">
                    区块链是一种去中心化的账本技术，通过链式结构记录数据，确保信息公开透明、不可篡改。每个区块包含交易数据、时间戳和前一个区块的哈希值，形成不可逆的链式结构。这种技术广泛应用于加密货币、智能合约和数字身份验证等领域。
                  </p>
                  <div class="chapter-actions">
                    <span class="reading-time">
                      <el-icon><Clock /></el-icon>
                      5分钟阅读
                    </span>
                    <button class="chapter-btn">继续阅读</button>
                  </div>
                </div>
              </div>

              <div class="divider"></div>

              <!-- 金融学快速入门 -->
              <div class="reference-book">
                <div class="book-header">
                  <div class="book-meta">
                    <el-icon class="book-icon"><Document /></el-icon>
                    <div class="book-info">
                      <h3 class="book-title">金融学快速入门</h3>
                      <span class="book-stats">12章节 · 已读 8/12</span>
                    </div>
                  </div>
                  <div class="book-progress">
                    <div class="circular-progress">
                      <svg width="32" height="32">
                        <circle cx="16" cy="16" r="14" stroke="#3A3A3C" stroke-width="2" fill="none"></circle>
                        <circle cx="16" cy="16" r="14" stroke="#A2A2A2" stroke-width="2" fill="none" 
                          stroke-dasharray="87.9" stroke-dashoffset="22.0" transform="rotate(-90 16 16)"></circle>
                      </svg>
                      <span class="progress-percent">67%</span>
                    </div>
                  </div>
                </div>
                <div class="chapter-item">
                  <div class="chapter-header">
                    <span class="chapter-question">量化宽松是什么？</span>
                    <span class="chapter-tag">第八章</span>
                  </div>
                  <p class="chapter-content">
                    量化宽松主要是指中央银行通过购买国债等中长期债券，增加基础货币供给，降低长期利率，刺激经济增长。这种非常规货币政策通常在传统利率政策效果有限时使用，目的是向市场注入流动性，促进银行放贷和投资活动。
                  </p>
                  <div class="chapter-actions">
                    <span class="reading-time">
                      <el-icon><Clock /></el-icon>
                      8分钟阅读
                    </span>
                    <button class="chapter-btn">继续阅读</button>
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
import { reactive, ref, onMounted, onUnmounted, computed, nextTick, onActivated } from 'vue'
import { useRouter } from 'vue-router'
import WindowControls from '../components/WindowControls.vue'

export default {
  name: 'Dashboard',
  components: {
    WindowControls
  },
  setup() {
    const leftColumn = ref(null)
    const rightCard = ref(null)
    const router = useRouter()

    const applyRightCardLayout = () => {
      if (!leftColumn.value || !rightCard.value) return
      // 计算左列自然高度
      const leftRect = leftColumn.value.getBoundingClientRect()
      const children = leftColumn.value.children || []
      let naturalLeftHeight = leftColumn.value.scrollHeight
      if (children.length > 0) {
        const lastChild = children[children.length - 1]
        const lastRect = lastChild.getBoundingClientRect()
        naturalLeftHeight = Math.round(lastRect.bottom - leftRect.top)
      }
      const leftHeight = naturalLeftHeight

      // 锁定右卡片外层高度与容器布局
      const existingStyles = getComputedStyle(rightCard.value)
      const bgImage = existingStyles.backgroundImage || 'linear-gradient(145deg, #2C2C2E 0%, #28282A 100%)'
      const borderRadius = existingStyles.borderRadius || '12px'
      const border = existingStyles.border || '1px solid rgba(162, 162, 162, 0.08)'
      const boxShadow = existingStyles.boxShadow || '0 2px 8px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1)'

      rightCard.value.style.cssText = `
        height: ${leftHeight}px !important;
        min-height: ${leftHeight}px !important;
        max-height: ${leftHeight}px !important;
        overflow: hidden !important;
        flex: none !important;
        display: flex !important;
        flex-direction: column !important;
        box-sizing: border-box !important;
        padding: 18px !important;
        background: ${bgImage} !important;
        border-radius: ${borderRadius} !important;
        border: ${border} !important;
        box-shadow: ${boxShadow} !important;
      `

      // 内容区域高度与滚动
      const cardHeader = rightCard.value.querySelector('.card-header')
      const cardContent = rightCard.value.querySelector('.card-content')
      if (cardContent && cardHeader) {
        const headerStyles = getComputedStyle(cardHeader)
        const headerHeight = cardHeader.offsetHeight
        const headerMarginTop = parseFloat(headerStyles.marginTop) || 0
        const headerMarginBottom = parseFloat(headerStyles.marginBottom) || 16
        const paddingTop = 18
        const paddingBottom = 18
        const availableHeight = leftHeight - (headerHeight + headerMarginTop + headerMarginBottom) - paddingTop - paddingBottom

        cardContent.style.cssText = `
          height: ${availableHeight}px !important;
          max-height: ${availableHeight}px !important;
          overflow-y: auto !important;
          overflow-x: hidden !important;
          box-sizing: border-box !important;
          padding: 0 !important;
          margin: 0 !important;
        `
      }
    }

    const adjustRightHeight = () => {
      if (window.innerWidth <= 768) {
        if (rightCard.value) {
          rightCard.value.style.removeProperty('height')
          rightCard.value.style.removeProperty('min-height')
          rightCard.value.style.removeProperty('max-height')
          rightCard.value.style.removeProperty('flex')
        }
        return
      }
      applyRightCardLayout()
    }

    let resizeObserver = null
    let mutationObserver = null

    onMounted(() => {
      adjustRightHeight()

      if (leftColumn.value) {
        resizeObserver = new ResizeObserver(() => adjustRightHeight())
        resizeObserver.observe(leftColumn.value)
      }

      window.addEventListener('resize', adjustRightHeight)

      // 反回退：监听右卡片样式被外部改动，立即纠正
      if (rightCard.value) {
        mutationObserver = new MutationObserver(() => {
          // 若发现被改回了auto/none等，立即重新应用
          const s = rightCard.value.style
          const needsFix = !s.height || s.height === 'auto' || s.overflow !== 'hidden'
          if (needsFix) applyRightCardLayout()
        })
        mutationObserver.observe(rightCard.value, { attributes: true, attributeFilter: ['style', 'class'] })
      }

      setTimeout(adjustRightHeight, 50)
      setTimeout(adjustRightHeight, 100)
      setTimeout(adjustRightHeight, 200)
      setTimeout(adjustRightHeight, 500)
      setTimeout(adjustRightHeight, 1000)

      router.afterEach((to) => {
        if (to.name === 'Dashboard') {
          nextTick(() => {
            setTimeout(adjustRightHeight, 50)
            setTimeout(adjustRightHeight, 150)
            setTimeout(adjustRightHeight, 300)
          })
        }
      })
    })

    onUnmounted(() => {
      window.removeEventListener('resize', adjustRightHeight)
      if (resizeObserver) resizeObserver.disconnect()
      if (mutationObserver) mutationObserver.disconnect()
    })
    
    // 当组件被激活时（如果使用了keep-alive）
    onActivated(() => {
      setTimeout(adjustRightHeight, 50)
      setTimeout(adjustRightHeight, 150)
    })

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
          console.warn('获取一言失败，尝试使用备用API:', err)
          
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
              console.warn('备用API也失败，使用默认文本:', backupErr)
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
      // 桌面端默认使用本地文案，避免启动时因外部 API 不可达产生干扰性网络错误。
    })

    return {
      leftColumn,
      rightCard,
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
  justify-content: space-between;
  padding: 20px 0;
  border-right: 1px solid #3A3A3C;
  border-top-left-radius: 12px;
  border-bottom-left-radius: 12px;
}

/* 侧边栏上部区域 */
.sidebar-top {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 35px;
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

/* 用户头像样式 */
.user-avatar {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.avatar-circle {
  width: 42px;
  height: 42px;
  border-radius: 50%;
  background: linear-gradient(135deg, #2C2C2E 0%, #3A3A3C 100%);
  border: 2px solid rgba(162, 162, 162, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.avatar-circle:hover {
  border-color: rgba(162, 162, 162, 0.4);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.avatar-circle .el-icon {
  font-size: 22px;
  color: #A2A2A2;
}

/* 导航按钮组样式 */
.nav-buttons-main {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.nav-buttons-bottom {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 6px; /* 略微上移设置图标整体位置 */
}

.nav-buttons-bottom .sidebar-icon {
  transform: translateY(-4px);
}

/* 主内容区域 */
.main-content {
  flex: 1;
  padding: 20px 16px;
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

.hitokoto-author {
  color: #8E8E93;
  margin-left: 10px;
  transition: color 0.3s ease;
}

.welcome-subtitle:hover .hitokoto-author {
  color: #A2A2A2;
}

.hitokoto-content {
  animation: pulse 2.5s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

.hitokoto-content span {
  animation: pulse 2.5s cubic-bezier(0.4, 0, 0.6, 1) infinite;
  animation-delay: 0.8s;
}

@keyframes pulse {
  0% { opacity: 0.6; }
  50% { opacity: 1; }
  100% { opacity: 0.6; }
}

/* 内容布局 - 优化间距，调整为2:1比例 */
.content-layout {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 16px;
  max-width: 1000px;
  margin: 0 auto;
  margin-top: 8px;
}

/* 卡片样式 - 优化配色和层次 */
.card {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border-radius: 12px;
  padding: 18px;
  border: 1px solid rgba(162, 162, 162, 0.08);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1);
  width: 100%;
}

/* 今日计划卡片 - 横向扁平设计 */
.left-column {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.left-column .today-plan-card {
  max-width: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.left-column .today-plan-card .card-header {
  margin-bottom: 10px;
}

.left-column .today-plan-card .plan-card {
  padding: 12px;
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 正方形卡片行 */
.square-cards-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.square-card {
  aspect-ratio: 1;
  padding: 16px;
  display: flex;
  flex-direction: column;
}

.square-card-content {
  display: flex;
  flex-direction: column;
  height: 100%;
  justify-content: space-between;
  padding: 4px;
}

.module-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.module-icon {
  font-size: 20px;
  color: #A2A2A2;
  flex-shrink: 0;
}

.square-card-title {
  font-size: 16px;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0;
}

.module-description {
  flex: 1;
  font-size: 13px;
  color: #8E8E93;
  line-height: 1.4;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
}

.module-action {
  margin-top: auto;
}

.module-btn {
  width: 100%;
  padding: 8px 12px;
  background: linear-gradient(135deg, #3A3A3C, #2C2C2E);
  color: #FFFFFF;
  border: 1px solid rgba(162, 162, 162, 0.2);
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: all 0.2s ease;
}

.module-btn:hover {
  background: linear-gradient(135deg, #4A4A4C, #3A3A3C);
  border-color: rgba(162, 162, 162, 0.3);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.module-btn .el-icon {
  font-size: 14px;
}

/* 模块卡片特殊样式 */
.refbook-card .module-icon {
  color: #34C759; /* 绿色 - 代表生成/创造 */
}

.teacherai-card .module-icon {
  color: #FF9F0A; /* 橙色 - 代表智能/分析 */
}

.square-card-data {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 个人参考书卡片 - 强制高度对齐设计 */
.right-column {
  display: flex;
  flex-direction: column;
}

.right-column .card {
  max-width: 100%;
  /* 移除所有可能影响高度的CSS属性，完全交给JS控制 */
  /* 不设置任何height、min-height、max-height */
  /* 不设置flex相关属性 */
  box-sizing: border-box;
  position: relative;
}

/* 可滚动内容区域样式 - 简化到最基本 */
.right-column .card-content {
  /* 不设置任何高度相关属性，由JS完全控制 */
  /* 滚动条样式 - 默认隐藏，悬停显示 */
  scrollbar-width: none; /* Firefox 默认隐藏 */
}

/* WebKit 默认隐藏 */
.right-column .card-content::-webkit-scrollbar {
  width: 6px;
  height: 6px;
  background: transparent;
}
.right-column .card-content::-webkit-scrollbar-thumb {
  background: transparent;
}

/* 悬停时显示滚动条 */
.right-column .card:hover .card-content { 
  scrollbar-width: thin; 
  scrollbar-color: #3A3A3C #2C2C2E;
}
.right-column .card:hover .card-content::-webkit-scrollbar {
  background: transparent;
}
.right-column .card:hover .card-content::-webkit-scrollbar-thumb {
  background: #3A3A3C;
  border-radius: 3px;
}
.right-column .card:hover .card-content::-webkit-scrollbar-thumb:hover {
  background: #4A4A4C;
}

/* 确保内容不会超出容器 */
.right-column .card-content .reference-book {
  /* 保持原有的margin-bottom */
  margin-bottom: 20px;
}

.right-column .card-content .reference-book:last-child {
  /* 最后一个元素移除下边距 */
  margin-bottom: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.card-title {
  font-size: 20px;
  font-weight: 700; /* 从 600 增加到 700 */
  color: #FFFFFF;
  margin: 0;
}

.progress-indicator {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}

.progress-text {
  font-size: 12px;
  color: #8E8E93;
}

.progress-bar {
  width: 60px;
  height: 3px;
  background-color: #3A3A3C;
  border-radius: 2px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #A2A2A2, #C0C0C2);
  border-radius: 2px;
  transition: width 0.3s ease;
}

.books-count {
  font-size: 12px;
  color: #8E8E93;
  background-color: rgba(162, 162, 162, 0.1);
  padding: 4px 8px;
  border-radius: 6px;
  border: 1px solid rgba(162, 162, 162, 0.2);
}

/* 计划卡片样式 - 改进层次结构 */
.plan-card {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border-radius: 10px;
  padding: 16px 16px 16px 20px; /* 左侧增加4px内边距 */
  border: 1px solid rgba(162, 162, 162, 0.15);
  display: flex;
  flex-direction: column;
}

.plan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.plan-content {
  flex: 1;
  overflow: hidden;
}

.plan-meta {
  display: flex;
  align-items: center;
  gap: 10px;
}

.plan-icon {
  font-size: 18px;
  color: #A2A2A2;
}

.plan-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.plan-name {
  font-size: 17px; /* 从 16px 增加到 17px */
  font-weight: 700; /* 从 600 增加到 700 */
  color: #FFFFFF;
}

.plan-duration {
  font-size: 11px;
  color: #8E8E93;
}

.plan-status {
  display: flex;
  align-items: center;
}

.status-badge {
  font-size: 10px;
  padding: 3px 8px;
  border-radius: 12px;
  font-weight: 500;
}

.status-badge.in-progress {
  background-color: rgba(52, 199, 89, 0.15);
  color: #34C759;
  border: 1px solid rgba(52, 199, 89, 0.3);
}

.day-section {
  border-radius: 8px;
  padding: 12px;
  background: linear-gradient(145deg, #2A2A2C 0%, #2C2C2E 100%);
  border: 1px solid rgba(162, 162, 162, 0.08);
  display: flex;
  flex-direction: column;
  height: 100%;
}

.day-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.day-header .el-icon {
  font-size: 14px;
  color: #A2A2A2;
}

.day-header span {
  font-size: 14px;
  font-weight: 600;
  color: #FFFFFF;
  flex: 1;
}

.day-badge {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 6px;
  background-color: rgba(255, 159, 10, 0.15);
  color: #FF9F0A;
  border: 1px solid rgba(255, 159, 10, 0.3);
}

/* 参考书样式 - 改进布局 */
.reference-book {
  margin-bottom: 20px;
}

.book-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.book-meta {
  display: flex;
  align-items: center;
  gap: 10px;
}

.book-icon {
  font-size: 16px;
  color: #A2A2A2;
}

.book-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.book-title {
  font-size: 16px;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0;
}

.book-stats {
  font-size: 11px;
  color: #8E8E93;
}

.book-progress {
  display: flex;
  align-items: center;
}

.circular-progress {
  position: relative;
  width: 32px;
  height: 32px;
}

.progress-percent {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 9px;
  font-weight: 600;
  color: #A2A2A2;
}

.chapter-item {
  padding: 12px;
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border-radius: 8px;
  border: 1px solid rgba(162, 162, 162, 0.15);
}

.chapter-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.chapter-question {
  font-size: 14px;
  font-weight: 600;
  color: #FFFFFF;
}

.chapter-tag {
  background: linear-gradient(135deg, #2C2C2E, #3A3A3C);
  color: #8E8E93;
  font-size: 10px;
  padding: 3px 8px;
  border-radius: 6px;
  border: 1px solid rgba(162, 162, 162, 0.15);
  font-weight: 500;
}

.chapter-tag.current {
  background: linear-gradient(135deg, rgba(52, 199, 89, 0.2), rgba(52, 199, 89, 0.1));
  color: #34C759;
  border-color: rgba(52, 199, 89, 0.3);
}

.chapter-content {
  font-size: 12px;
  color: #E5E5EA;
  line-height: 1.4;
  margin: 0 0 10px 0;
  white-space: normal;
  overflow: visible;
  text-overflow: initial;
}

.chapter-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chapter-btn {
  font-size: 10px;
  padding: 4px 10px;
  border-radius: 6px;
  background: transparent;
  color: #E5E5EA;
  border: 1px solid rgba(162, 162, 162, 0.15);
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s ease;
}

.chapter-btn:hover {
  border-color: rgba(162, 162, 162, 0.25);
  background: rgba(162, 162, 162, 0.05);
  transform: translateY(-1px);
}

.reading-time {
  font-size: 10px;
  color: #8E8E93;
  background: rgba(142, 142, 147, 0.1);
  padding: 3px 8px;
  border-radius: 6px;
  border: 1px solid rgba(142, 142, 147, 0.15);
  font-weight: 500;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.reading-time .el-icon {
  font-size: 11px;
  color: #8E8E93;
}

/* 分割线 */
.divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(162, 162, 162, 0.15), transparent);
  margin: 16px 0;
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
  color: #A2A2A2;
  font-weight: 500;
}

.hitokoto-menu-item-name {
  margin-right: 12px;
}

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
  background-color: rgba(162, 162, 162, 0.7);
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

/* 追加简化后所需样式 */
.plan-header-inline {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(162, 162, 162, 0.06);
}

.plan-header-inline .plan-icon {
  font-size: 16px;
  color: #A2A2A2;
  flex-shrink: 0;
}

.plan-header-inline .plan-name {
  font-size: 17px; /* 从 16px 增加到 17px */
  font-weight: 700; /* 从 600 增加到 700 */
  color: #FFFFFF;
  flex-shrink: 0;
}

.plan-header-inline .plan-duration {
  font-size: 11px;
  color: #8E8E93;
  margin-left: auto;
  flex-shrink: 0;
}

.plan-header-inline .status-badge {
  flex-shrink: 0;
}

/* 正文内容区域 */
.plan-content-area {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-left: 30px; /* 新增：内容区域右移 */
}

.day-title-section {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  margin-left: -30px; /* 抵消父容器的右移，使标题与左边缘对齐 */
}

.day-icon {
  font-size: 20px; /* 从 14px 增加到 15px */
  color: #A2A2A2;
  flex-shrink: 0;
}

.day-title {
  font-size: 16px; /* 从 15px 增加到 16px */
  font-weight: 700; /* 从 600 增加到 700 */
  color: #FFFFFF;
}

.task-line {
  font-size: 14px; /* 从 13px 增加到 14px */
  font-weight: 700; /* 新增：增加字重 */
  color: #E5E5EA;
  line-height: 1.5; /* 从 1.4 增加到 1.5 */
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 2px; /* 新增：增加行间距 */
}

.task-line .el-icon {
  font-size: 14px;
  color: #A2A2A2;
  flex-shrink: 0;
}

.task-line .task-text {
  flex: 1;
}

.task-line .task-time {
  font-size: 11px;
  color: #8E8E93;
  flex-shrink: 0;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .content-layout {
    grid-template-columns: 2fr 1fr;
    gap: 12px;
    max-width: 900px;
  }
  
  .left-column .card,
  .right-column .card {
    max-width: 100%;
  }

  /* 保持JavaScript动态高度控制 */
}

@media (max-width: 768px) {
  .content-layout {
    grid-template-columns: 1fr;
    max-width: 480px;
  }
  
  .left-column .card,
  .right-column .card {
    max-width: 100%;
  }
  
  /* 移动端特殊处理：恢复自然高度 */
  .right-column .card {
    height: auto !important;
    min-height: auto !important;
    max-height: none !important;
    flex: auto !important;
  }
  
  /* 移动端卡片内容不限制高度 */
  .card-content {
    height: auto !important;
    max-height: none !important;
    overflow: visible !important;
  }
  
  .main-content {
    padding: 14px;
  }
}
</style> 