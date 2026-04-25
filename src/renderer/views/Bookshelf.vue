<template>
  <div class="bookshelf">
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
          <div class="sidebar-icon" :class="{ active: currentPage === 'dashboard' }" @click="$router.push('/')">
            <el-icon><DataLine /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'refbook' }" @click="$router.push('/refbook')">
            <el-icon><Document /></el-icon>
          </div>
          <div class="sidebar-icon" :class="{ active: currentPage === 'bookshelf' }">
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
        <div class="page-title">我的书架</div>
        <div class="subtitle">管理和阅读您的个性化参考书收藏</div>
      </header>
      
      <!-- 双窗口布局 -->
      <div class="dual-window-layout">
        <!-- 左侧：书架列表窗口 -->
        <div class="bookshelf-window">
          <div class="window-header">
            <h3 class="window-title">参考书列表</h3>
          </div>
          <div class="bookshelf-content">
            <!-- 书籍列表 -->
            <div 
              v-for="book in books" 
              :key="book.id" 
              class="book-item"
              :class="{ active: selectedBook?.id === book.id }"
              @click="selectBook(book)"
            >
              <div class="book-item-icon">
                <el-icon><Document /></el-icon>
              </div>
              <div class="book-item-info">
                <div class="book-item-title">{{ book.title }}</div>
                                 <div class="book-item-meta">
                   <span class="book-progress">{{ book.progress }}%</span>
                 </div>
                <div class="book-status" :class="book.status">
                  {{ getStatusText(book.status) }}
                </div>
              </div>
            </div>
            
            <!-- 空状态 -->
            <div v-if="books.length === 0" class="empty-bookshelf">
              <el-icon><CollectionTag /></el-icon>
              <p>暂无参考书</p>
            </div>
          </div>
        </div>
        
        <!-- 右侧：正在阅读窗口 -->
        <div class="reading-window">
          <div class="window-header">
            <h3 class="window-title">
              {{ selectedBook ? selectedBook.title : '选择一本书开始阅读' }}
            </h3>
            <div v-if="selectedBook" class="reading-controls">
              <button class="control-btn" @click="prevChapter" :disabled="currentChapter <= 1">
                <el-icon><ArrowLeft /></el-icon>
              </button>
              <span class="chapter-info">{{ currentChapter }}/{{ selectedBook.totalChapters }}</span>
              <button class="control-btn" @click="nextChapter" :disabled="currentChapter >= selectedBook.totalChapters">
                <el-icon><ArrowRight /></el-icon>
              </button>
            </div>
          </div>
          <div class="reading-content">
            <!-- 有选中书籍时显示阅读内容 -->
            <div v-if="selectedBook" class="book-reading-area">
              <div class="chapter-title">第{{ currentChapter }}章</div>
              <div class="chapter-content">
                <p>{{ getChapterContent(selectedBook, currentChapter) }}</p>
              </div>
            </div>
            
            <!-- 无选中书籍时显示引导 -->
            <div v-else class="empty-reading-state">
              <div class="empty-reading-icon">
                <el-icon><Reading /></el-icon>
              </div>
              <div class="empty-reading-title">开始阅读</div>
              <div class="empty-reading-description">
                从左侧书架中选择一本参考书开始您的学习之旅
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import WindowControls from '../components/WindowControls.vue'

export default {
  name: 'Bookshelf',
  components: {
    WindowControls
  },
  setup() {
    const currentPage = ref('bookshelf')
    const selectedBook = ref(null)
    const currentChapter = ref(1)

    // 模拟书籍数据
    const books = ref([
      {
        id: 1,
        title: 'Web3快捷入门',
        category: '技术',
        status: 'reading',
        progress: 25,
        chaptersRead: 2,
        totalChapters: 8,
        createdAt: '2024-12-15',
        lastReadAt: '2024-12-21'
      },
      {
        id: 2,
        title: '金融学快速入门',
        category: '商业',
        status: 'reading',
        progress: 67,
        chaptersRead: 8,
        totalChapters: 12,
        createdAt: '2024-12-10',
        lastReadAt: '2024-12-20'
      },
      {
        id: 3,
        title: 'Python数据分析实战',
        category: '技术',
        status: 'completed',
        progress: 100,
        chaptersRead: 15,
        totalChapters: 15,
        createdAt: '2024-11-28',
        lastReadAt: '2024-12-18'
      },
      {
        id: 4,
        title: '机器学习基础',
        category: '科学',
        status: 'unread',
        progress: 0,
        chaptersRead: 0,
        totalChapters: 10,
        createdAt: '2024-12-20',
        lastReadAt: null
      },
      {
        id: 5,
        title: '市场营销策略',
        category: '商业',
        status: 'reading',
        progress: 45,
        chaptersRead: 5,
        totalChapters: 11,
        createdAt: '2024-12-05',
        lastReadAt: '2024-12-19'
      }
    ])

    // 方法
    const getStatusText = (status) => {
      const statusMap = {
        unread: '未开始',
        reading: '阅读中',
        completed: '已完成'
      }
      return statusMap[status] || '未知'
    }

    const selectBook = (book) => {
      selectedBook.value = book
      currentChapter.value = book.chaptersRead + 1 || 1
    }

    const prevChapter = () => {
      if (currentChapter.value > 1) {
        currentChapter.value--
      }
    }

    const nextChapter = () => {
      if (selectedBook.value && currentChapter.value < selectedBook.value.totalChapters) {
        currentChapter.value++
      }
    }

    const getChapterContent = (book, chapter) => {
      // 模拟章节内容
      const contents = {
        1: `欢迎来到《${book.title}》第${chapter}章。这里是本章的主要内容介绍...`,
        2: `在第${chapter}章中，我们将深入探讨${book.category}领域的核心概念...`,
        3: `第${chapter}章重点讲解实际应用案例和最佳实践...`
      }
      return contents[chapter] || `这是《${book.title}》第${chapter}章的内容。在这一章中，我们将学习更多关于${book.category}的知识和技能。`
    }

    // 初始选择第一本书
    onMounted(() => {
      if (books.value.length > 0) {
        selectBook(books.value[0])
      }
    })

    return {
      currentPage,
      selectedBook,
      currentChapter,
      books,
      getStatusText,
      selectBook,
      prevChapter,
      nextChapter,
      getChapterContent
    }
  }
}
</script>

<style scoped>
.bookshelf {
  display: flex;
  height: 100vh;
  background-color: #1C1C1E;
  color: #FFFFFF;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  border-radius: 12px;
  overflow: hidden;
}

/* 复用侧边栏样式 */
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
  margin-bottom: 6px;
}

.nav-buttons-bottom .sidebar-icon {
  transform: translateY(-4px);
}

/* 移除进度条样式，保持与仪表盘一致 */

/* 主内容区域 */
.main-content {
  flex: 1;
  padding: 20px 16px;
  overflow: hidden;
  background-color: #1C1C1E;
  border-top-right-radius: 12px;
  border-bottom-right-radius: 12px;
  display: flex;
  flex-direction: column;
  position: relative;
}

/* 头部样式 */
.header {
  padding: 6px 0 8px 0;
  margin-bottom: 16px;
  margin-top: 8px;
  flex-shrink: 0;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0 0 6px 0;
}

.subtitle {
  font-size: 14px;
  color: #8E8E93;
  margin: 0;
}

/* 双窗口布局 */
.dual-window-layout {
  flex: 1;
  display: grid;
  grid-template-columns: 2fr 7fr;
  gap: 16px;
  overflow: hidden;
}

/* 窗口通用样式 */
.bookshelf-window,
.reading-window {
  background: linear-gradient(145deg, #2C2C2E 0%, #28282A 100%);
  border-radius: 12px;
  border: 1px solid rgba(162, 162, 162, 0.08);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  height: 100%;
}

/* 窗口头部 */
.window-header {
  padding: 16px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.window-title {
  font-size: 16px;
  font-weight: 600;
  color: #FFFFFF;
  margin: 0;
}

/* 阅读控制按钮 */
.reading-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.control-btn {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 6px;
  background: rgba(162, 162, 162, 0.1);
  color: #A2A2A2;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.control-btn:hover:not(:disabled) {
  background: rgba(162, 162, 162, 0.2);
  color: #FFFFFF;
}

.control-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.chapter-info {
  font-size: 14px;
  color: #A2A2A2;
  min-width: 60px;
  text-align: center;
}

/* 书架内容区域 */
.bookshelf-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.bookshelf-content::-webkit-scrollbar {
  width: 6px;
}

.bookshelf-content::-webkit-scrollbar-track {
  background: transparent;
}

.bookshelf-content::-webkit-scrollbar-thumb {
  background: rgba(162, 162, 162, 0.3);
  border-radius: 3px;
}

.bookshelf-content::-webkit-scrollbar-thumb:hover {
  background: rgba(162, 162, 162, 0.5);
}

/* 书籍项目 */
.book-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  margin-bottom: 8px;
}

.book-item:hover {
  background: rgba(162, 162, 162, 0.05);
}

.book-item.active {
  background: rgba(162, 162, 162, 0.1);
  border: 1px solid rgba(162, 162, 162, 0.2);
}

.book-item-icon {
  width: 32px;
  height: 32px;
  background: linear-gradient(145deg, #1A1A1C 0%, #1C1C1E 100%);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #A2A2A2;
  font-size: 16px;
  flex-shrink: 0;
}

.book-item-info {
  flex: 1;
  min-width: 0;
}

.book-item-title {
  font-size: 14px;
  font-weight: 600;
  color: #FFFFFF;
  margin-bottom: 4px;
  line-height: 1.3;
}

.book-item-meta {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
  font-size: 11px;
  color: #8E8E93;
}

.book-category {
  background: rgba(162, 162, 162, 0.1);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 10px;
}

.book-progress {
  color: #A2A2A2;
  font-weight: 500;
}

.book-status {
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 6px;
  display: inline-block;
}

.book-status.unread {
  background: rgba(142, 142, 147, 0.15);
  color: #8E8E93;
}

.book-status.reading {
  background: rgba(255, 159, 10, 0.15);
  color: #FF9F0A;
}

.book-status.completed {
  background: rgba(52, 199, 89, 0.15);
  color: #34C759;
}

/* 书架空状态 */
.empty-bookshelf {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  text-align: center;
  color: #8E8E93;
}

.empty-bookshelf .el-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

/* 阅读内容区域 */
.reading-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.reading-content::-webkit-scrollbar {
  width: 6px;
}

.reading-content::-webkit-scrollbar-track {
  background: transparent;
}

.reading-content::-webkit-scrollbar-thumb {
  background: rgba(162, 162, 162, 0.3);
  border-radius: 3px;
}

.reading-content::-webkit-scrollbar-thumb:hover {
  background: rgba(162, 162, 162, 0.5);
}

/* 阅读区域 */
.book-reading-area {
  max-width: 800px;
}

.chapter-title {
  font-size: 20px;
  font-weight: 600;
  color: #FFFFFF;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(162, 162, 162, 0.1);
}

.chapter-content {
  font-size: 16px;
  line-height: 1.6;
  color: #E5E5EA;
}

.chapter-content p {
  margin: 0 0 16px 0;
}

/* 阅读空状态 */
.empty-reading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-align: center;
  gap: 16px;
}

.empty-reading-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(162, 162, 162, 0.1), rgba(162, 162, 162, 0.05));
  border: 1px solid rgba(162, 162, 162, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 8px;
}

.empty-reading-icon .el-icon {
  font-size: 32px;
  color: #8E8E93;
}

.empty-reading-title {
  font-size: 18px;
  font-weight: 600;
  color: #FFFFFF;
  margin-bottom: 4px;
}

.empty-reading-description {
  font-size: 14px;
  color: #8E8E93;
  line-height: 1.4;
  max-width: 300px;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .dual-window-layout {
    grid-template-columns: 1fr 3fr;
  }
}

@media (max-width: 768px) {
  .dual-window-layout {
    grid-template-columns: 1fr;
    grid-template-rows: auto 1fr;
  }
  
  .main-content {
    padding: 14px;
  }
  
  .window-header {
    padding: 12px 16px;
  }
  
  .reading-controls {
    gap: 8px;
  }
  
  .chapter-info {
    font-size: 12px;
  }
}
</style> 