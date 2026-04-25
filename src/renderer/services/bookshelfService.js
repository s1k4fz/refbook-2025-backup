// 书架服务 - 管理用户的参考书收藏
// 将来可以与后端API集成

class BookshelfService {
  constructor() {
    this.books = []
    this.storageKey = 'refbook_bookshelf'
    this.loadBooks()
  }

  // 从本地存储加载书籍
  loadBooks() {
    try {
      const stored = localStorage.getItem(this.storageKey)
      if (stored) {
        this.books = JSON.parse(stored)
      } else {
        // 初始化示例数据
        this.books = this.getDefaultBooks()
        this.saveBooks()
      }
    } catch (error) {
      console.error('加载书架数据失败:', error)
      this.books = this.getDefaultBooks()
    }
  }

  // 保存书籍到本地存储
  saveBooks() {
    try {
      localStorage.setItem(this.storageKey, JSON.stringify(this.books))
    } catch (error) {
      console.error('保存书架数据失败:', error)
    }
  }

  // 获取默认示例书籍
  getDefaultBooks() {
    return [
      {
        id: 1,
        title: 'Web3快捷入门',
        category: '技术',
        status: 'reading',
        progress: 25,
        chaptersRead: 2,
        totalChapters: 8,
        createdAt: '2024-12-15',
        lastReadAt: '2024-12-21',
        description: '深入浅出的Web3技术入门指南',
        tags: ['区块链', '智能合约', 'DeFi']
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
        lastReadAt: '2024-12-20',
        description: '现代金融理论与实践指南',
        tags: ['投资', '风险管理', '市场分析']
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
        lastReadAt: '2024-12-18',
        description: '从基础到高级的Python数据分析教程',
        tags: ['Python', '数据科学', '机器学习']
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
        lastReadAt: null,
        description: '机器学习核心概念与算法解析',
        tags: ['人工智能', '算法', '深度学习']
      }
    ]
  }

  // 获取所有书籍
  getAllBooks() {
    return [...this.books]
  }

  // 根据ID获取书籍
  getBookById(id) {
    return this.books.find(book => book.id === id)
  }

  // 添加新书籍
  addBook(bookData) {
    const newBook = {
      id: Date.now(), // 临时使用时间戳作为ID
      ...bookData,
      createdAt: new Date().toISOString().split('T')[0],
      status: 'unread',
      progress: 0,
      chaptersRead: 0,
      lastReadAt: null
    }
    
    this.books.unshift(newBook) // 添加到开头
    this.saveBooks()
    return newBook
  }

  // 更新书籍
  updateBook(id, updates) {
    const index = this.books.findIndex(book => book.id === id)
    if (index !== -1) {
      this.books[index] = { ...this.books[index], ...updates }
      
      // 如果更新了阅读进度，更新最后阅读时间
      if (updates.chaptersRead !== undefined) {
        this.books[index].lastReadAt = new Date().toISOString().split('T')[0]
        
        // 自动计算进度百分比
        if (this.books[index].totalChapters > 0) {
          this.books[index].progress = Math.round(
            (this.books[index].chaptersRead / this.books[index].totalChapters) * 100
          )
          
          // 自动更新状态
          if (this.books[index].progress === 0) {
            this.books[index].status = 'unread'
          } else if (this.books[index].progress === 100) {
            this.books[index].status = 'completed'
          } else {
            this.books[index].status = 'reading'
          }
        }
      }
      
      this.saveBooks()
      return this.books[index]
    }
    return null
  }

  // 删除书籍
  deleteBook(id) {
    const index = this.books.findIndex(book => book.id === id)
    if (index !== -1) {
      const deletedBook = this.books.splice(index, 1)[0]
      this.saveBooks()
      return deletedBook
    }
    return null
  }

  // 搜索书籍
  searchBooks(query) {
    if (!query.trim()) {
      return this.getAllBooks()
    }
    
    const searchTerm = query.toLowerCase()
    return this.books.filter(book => 
      book.title.toLowerCase().includes(searchTerm) ||
      book.category.toLowerCase().includes(searchTerm) ||
      book.description?.toLowerCase().includes(searchTerm) ||
      book.tags?.some(tag => tag.toLowerCase().includes(searchTerm))
    )
  }

  // 按条件筛选书籍
  filterBooks(filters) {
    return this.books.filter(book => {
      // 状态筛选
      if (filters.status && filters.status.length > 0) {
        if (!filters.status.includes(book.status)) {
          return false
        }
      }
      
      // 分类筛选
      if (filters.categories && filters.categories.length > 0) {
        if (!filters.categories.includes(book.category)) {
          return false
        }
      }
      
      // 进度筛选
      if (filters.progressRange) {
        const { min, max } = filters.progressRange
        if (book.progress < min || book.progress > max) {
          return false
        }
      }
      
      return true
    })
  }

  // 获取统计信息
  getStatistics() {
    const total = this.books.length
    const unread = this.books.filter(book => book.status === 'unread').length
    const reading = this.books.filter(book => book.status === 'reading').length
    const completed = this.books.filter(book => book.status === 'completed').length
    const totalChapters = this.books.reduce((sum, book) => sum + book.totalChapters, 0)
    const readChapters = this.books.reduce((sum, book) => sum + book.chaptersRead, 0)
    
    return {
      total,
      unread,
      reading,
      completed,
      totalChapters,
      readChapters,
      averageProgress: total > 0 ? Math.round(
        this.books.reduce((sum, book) => sum + book.progress, 0) / total
      ) : 0
    }
  }

  // 导出书籍数据
  exportBooks() {
    return {
      exportedAt: new Date().toISOString(),
      version: '1.0',
      books: this.getAllBooks()
    }
  }

  // 导入书籍数据
  importBooks(data) {
    try {
      if (data.books && Array.isArray(data.books)) {
        // 合并导入的书籍，避免ID冲突
        const maxId = Math.max(...this.books.map(book => book.id), 0)
        const importedBooks = data.books.map((book, index) => ({
          ...book,
          id: maxId + index + 1 // 重新分配ID
        }))
        
        this.books = [...this.books, ...importedBooks]
        this.saveBooks()
        return importedBooks.length
      }
      return 0
    } catch (error) {
      console.error('导入书籍数据失败:', error)
      throw new Error('导入数据格式错误')
    }
  }
}

// 创建单例实例
const bookshelfService = new BookshelfService()

export default bookshelfService 