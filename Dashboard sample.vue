<template>
  <div class="app-container" :class="{ 'dark-mode': darkMode }">
    <!-- 侧边栏 -->
    <div class="sidebar">
      <div class="logo-container">
        <div class="logo-icon">
          <i class="material-icons-round" style="font-size: 18px;">home</i>
        </div>
        <div class="logo-text">AI日程助理</div>
      </div>
      
      <div class="user-profile">
        <div class="user-avatar">
          <img src="@/assets/images/default-avatar.png" alt="用户头像" data-is-user-avatar="true" style="width: 100%; height: 100%; object-fit: cover; border-radius: 50%;">
        </div>
        <div class="user-info">
          <div class="user-name">{{ sidebarUserName }}</div>
          <div class="user-email">{{ userEmail }}</div>
        </div>
      </div>
      
      <div class="nav-container">
        <router-link to="/dashboard" class="nav-item" :class="{ 'active': $route.path === '/dashboard' }">
          <div class="nav-icon">
            <i class="material-icons-round" style="font-size: 18px;">dashboard</i>
          </div>
          <div class="nav-text">仪表盘</div>
        </router-link>
        <router-link to="/schedule" class="nav-item" :class="{ 'active': $route.path === '/schedule' }">
          <div class="nav-icon">
            <i class="material-icons-round" style="font-size: 18px;">calendar_today</i>
          </div>
          <div class="nav-text">日程规划</div>
        </router-link>
        <router-link to="/notes" class="nav-item" :class="{ 'active': $route.path === '/notes' }">
          <div class="nav-icon">
            <i class="material-icons-round" style="font-size: 18px;">note</i>
          </div>
          <div class="nav-text">备忘录</div>
        </router-link>
        <router-link to="/contacts" class="nav-item" :class="{ 'active': $route.path === '/contacts' }">
          <div class="nav-icon">
            <i class="material-icons-round" style="font-size: 18px;">people</i>
          </div>
          <div class="nav-text">联系人</div>
        </router-link>
        <router-link to="/ai-chat" class="nav-item" :class="{ 'active': $route.path === '/ai-chat' }">
          <div class="nav-icon">
            <i class="material-icons-round" style="font-size: 18px;">psychology</i>
          </div>
          <div class="nav-text">AI辅助决策</div>
        </router-link>
        <router-link to="/self-profile" class="nav-item" :class="{ 'active': $route.path === '/self-profile' }">
          <div class="nav-icon">
            <i class="material-icons-round" style="font-size: 18px;">person</i>
          </div>
          <div class="nav-text">个人主页</div>
        </router-link>
      </div>
      
      <div class="bottom-nav">
        <router-link to="/settings" class="nav-item" :class="{ 'active': $route.path === '/settings' }">
          <div class="nav-icon">
            <i class="material-icons-round" style="font-size: 18px;">settings</i>
          </div>
          <div class="nav-text">设置</div>
        </router-link>
        <div class="nav-item" @click="logout">
          <div class="nav-icon">
            <i class="material-icons-round" style="font-size: 18px;">logout</i>
          </div>
          <div class="nav-text">退出</div>
        </div>
      </div>
    </div>
    
    <!-- 主内容区 -->
    <div class="main-container">
      <div class="header">
        <div class="page-title">仪表盘</div>
        <div style="display: flex; gap: 12px; align-items: center; margin-right: 130px;">
          <div class="search-container">
            <input type="text" placeholder="搜索">
          </div>
          <!-- 昼夜切换按钮垂直居中对齐 -->
          <div style="display: flex; align-items: center; height: 42px;">
            <ThemeSwitch v-model="darkMode"></ThemeSwitch>
          </div>
        </div>
      </div>
      
      <!-- 欢迎区域 -->
      <div class="welcome-section">
        <h2 class="welcome-title" id="greetingText">下午好，脾酪氨酸激酶</h2>
        <!-- 右键可打开分类菜单 -->
        <div class="welcome-subtitle" id="hitokoto" @click="fetchHitokoto" @contextmenu.prevent="openHitokotoMenu($event)" style="opacity: 1;">
          <div class="hitokoto-content">
            系统日期: {{ systemDate }}
          </div>
        </div>
      </div>
      
      <div class="dashboard-grid" id="dashboardGrid">
        <!-- 今日任务卡片 -->
        <div class="card card-large">
          <div class="card-title">
            <span>今日任务</span>
            <div class="icon">
              <i class="material-icons-round" style="font-size: 16px;">check_circle</i>
            </div>
          </div>
          <div class="card-content">
            <!-- 任务过滤器 -->
            <div class="task-filter">
              <button class="filter-btn" 
                   :class="{ active: activeFilter === 'all' }" 
                   data-filter="all"
                   @click="setFilter('all')">全部</button>
              <button class="filter-btn" 
                   :class="{ active: activeFilter === 'important' }" 
                   data-filter="important"
                   @click="setFilter('important')">重要</button>
              <button class="filter-btn" 
                   :class="{ active: activeFilter === 'today' }" 
                   data-filter="today"
                   @click="setFilter('today')">今日到期</button>
              <button class="filter-btn" 
                   :class="{ active: activeFilter === 'expired' }" 
                   data-filter="expired"
                   @click="setFilter('expired')">已过期</button>
              <div class="add-task-btn-small" @click="addNewTask">
                <i class="material-icons-round" style="font-size: 14px;">add</i>
                <span>添加任务</span>
              </div>
            </div>
            
            <!-- 任务列表 -->
            <div class="task-list">
              <div v-for="task in filteredTasks" :key="task.id" class="task-item" 
                  :class="{
                    'task-completed': task.completed
                  }">
                <div class="task-check" :class="{ 'checked': task.completed }" @click="toggleTaskCompletion(task.id)"></div>
                <div class="task-content">
                  <div class="task-title-row">
                    <div class="task-title" :style="{ textDecoration: task.completed ? 'line-through' : 'none', color: task.completed ? 'var(--text-secondary)' : 'var(--text-color)' }">{{ task.title }}</div>
                    <span v-if="task.completed && shouldShowRemoveSoonLabel(task.completedAt)" class="task-remove-time">
                      <i class="material-icons-round" style="font-size: 12px; margin-right: 2px;">timer_off</i>
                      建议移除
                    </span>
                  </div>
                  <div class="task-detail">
                    <span class="task-time">
                      <i class="material-icons-round" style="font-size: 12px; margin-right: 2px;">schedule</i>
                      {{ task.startTime }} - {{ task.endTime }}
                    </span>
                    <span class="task-date" v-if="task.dueDate">
                      <i class="material-icons-round" style="font-size: 12px; margin-right: 2px;">event</i>
                      {{ task.dueDate }}
                    </span>
                    <span v-if="task.location" class="task-location">
                      <i class="material-icons-round" style="font-size: 12px; margin-right: 2px;">place</i>
                      {{ task.location }}
                    </span>
                    <span v-if="task.tag" class="task-tag">
                      <i class="material-icons-round" style="font-size: 12px; margin-right: 2px;">label</i>
                      {{ task.tag }}
                    </span>
                  </div>
                </div>
                <div class="task-right-container">
                  <span class="task-priority" :class="task.priority">{{ getPriorityText(task.priority) }}</span>
                  <div class="task-actions">
                    <i class="material-icons-round task-action-btn" @click="editTask(task)">edit</i>
                    <i class="material-icons-round task-action-btn" @click="deleteTask(task.id)">delete</i>
                  </div>
                </div>
              </div>
              <div v-if="filteredTasks.length === 0" class="empty-state">
                <div class="empty-icon">
                  <i class="material-icons-round">event_busy</i>
                </div>
                <div class="empty-text" v-if="tasks.length === 0">还没有任务，点击上方"添加任务"按钮添加一个吧！</div>
                <div class="empty-text" v-else-if="activeFilter === 'important'">没有重要任务，可以将任务优先级设为"高"来标记重要任务。</div>
                <div class="empty-text" v-else-if="activeFilter === 'today'">没有今日到期的任务。</div>
                <div class="empty-text" v-else-if="activeFilter === 'expired'">没有已过期的任务。</div>
                <div class="empty-text" v-else>当前筛选条件下没有匹配的任务。</div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- AI建议卡片 -->
        <div class="card">
          <div class="card-title">
            <span>AI智能建议</span>
            <div class="icon">
              <i class="material-icons-round" style="font-size: 16px;">lightbulb</i>
            </div>
          </div>
          <div class="card-content">
            <!-- 加载状态 -->
            <div v-if="isLoadingAiSuggestions" class="ai-loading-state">
              <div class="ai-loading-indicator">
                <i class="material-icons-round rotating">autorenew</i>
              </div>
              <div class="ai-loading-text">正在生成智能建议...</div>
            </div>
            
            <!-- 建议内容 -->
            <div v-else>
              <div v-for="(suggestion, index) in aiSuggestions" :key="index" class="ai-suggestion">
              <div class="ai-icon">AI</div>
              <div class="ai-content">
                  <div class="ai-title">{{ suggestion.title }}</div>
                  <div class="ai-text">{{ suggestion.content }}</div>
              </div>
            </div>
              
              <!-- 无建议时的空状态 -->
              <div v-if="aiSuggestions.length === 0" class="empty-state ai-empty-state">
                <div class="empty-illustration">
                  <svg width="60" height="60" viewBox="0 0 60 60" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <rect x="15" y="15" width="30" height="30" rx="2" stroke="#D9D9D9" stroke-width="1.5"/>
                    <path d="M22 25H38" stroke="#D9D9D9" stroke-width="1.5" stroke-linecap="round"/>
                    <path d="M22 30H38" stroke="#D9D9D9" stroke-width="1.5" stroke-linecap="round"/>
                    <path d="M22 35H32" stroke="#D9D9D9" stroke-width="1.5" stroke-linecap="round"/>
                    <circle cx="42" cy="18" r="3" stroke="#C4C4C4" stroke-width="1.5"/>
                    <circle cx="18" cy="42" r="3" stroke="#C4C4C4" stroke-width="1.5"/>
                    <path d="M42 21V40.5C42 41.3284 41.3284 42 40.5 42H21" stroke="#C4C4C4" stroke-width="1.5" stroke-linecap="round"/>
                  </svg>
                </div>
                <div class="empty-text">暂无智能建议</div>
                <div class="minimal-btn" @click="loadAiSuggestions">
                  生成建议
                </div>
              </div>
              
              <!-- 已有建议时才显示刷新按钮 -->
              <div v-if="aiSuggestions.length > 0" class="minimal-btn-group">
                <div class="minimal-refresh-btn" @click="loadAiSuggestions">
                  <i class="material-icons-round">refresh</i>
                  <span>刷新</span>
                </div>
                <div class="minimal-clear-btn" @click="clearAiSuggestions">
                  <i class="material-icons-round">delete_outline</i>
                  <span>清空</span>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <WeatherCard />
        
        <!-- 习惯培养追踪卡片 -->
        <div class="card card-large">
          <div class="card-title">
            <span>习惯培养追踪</span>
            <div class="icon">
              <i class="material-icons-round" style="font-size: 16px;">psychology</i>
            </div>
          </div>
          <div class="card-content habit-scroll">
    <HabitTrackingCard />
          </div>
        </div>
        
        <!-- 近期效率一览卡片 (新版本) -->
        <EfficiencyCard />
        
        <!-- 未来安排卡片 -->
        <FutureArrangementsCard />
      </div>
      
      <!-- 拖拽提示和重置按钮 -->
      <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 10px; padding: 0 5px; margin-bottom: 5px;">
        <div style="font-size: 14px; color: var(--text-secondary); display: flex; align-items: center;">
          <i class="material-icons-round" style="font-size: 18px; margin-right: 5px; opacity: 0.7;">drag_indicator</i>
          <span>拖拽卡片调整布局</span>
        </div>
        <div id="resetLayout" class="reset-layout-btn" style="font-size: 14px; color: var(--primary-color); cursor: pointer; display: flex; align-items: center; padding: 5px 10px; border-radius: 4px; transition: all 0.2s ease;">
          <i class="material-icons-round" style="font-size: 18px; margin-right: 5px;">refresh</i>
          <span>重置布局</span>
        </div>
      </div>
    </div>
  </div>
  
  <!-- 任务编辑/添加模态框 - 放在主容器外部 -->
  <Teleport to="body">
    <transition name="modal-fade">
      <div v-show="showTaskModal" class="task-modal-backdrop" @click.self="closeTaskModal">
        <transition name="modal-scale">
          <div v-show="showTaskModal" class="task-modal" @click.stop>
            <div class="task-modal-header">
              <h3>{{ editingTask.id ? '编辑任务' : '添加任务' }}</h3>
              <i class="material-icons-round close-icon" @click="closeTaskModal">close</i>
            </div>
            <div class="task-modal-body">
              <div class="task-form-container">
                <!-- 左侧表单部分 -->
                <div class="task-form-left">
              <div class="form-group">
                <label for="taskTitle">任务标题</label>
                    <input type="text" id="taskTitle" v-model="editingTask.title" placeholder="请输入任务标题" @click.stop>
              </div>
              <div class="form-row">
                <div class="form-group half-width">
                  <label for="startTime">开始时间</label>
                      <input type="time" id="startTime" v-model="editingTask.startTime" @click.stop="showTimePickerOnClick">
                </div>
                <div class="form-group half-width">
                  <label for="endTime">结束时间</label>
                      <input type="time" id="endTime" v-model="editingTask.endTime" @click.stop="showTimePickerOnClick">
                </div>
              </div>
                  <div class="form-group duedate-group">
                <label for="dueDate">到期日期</label>
                    <input type="date" id="dueDate" v-model="editingTask.dueDate" @click.stop="showDatePickerOnClick">
              </div>
                </div>
                
                <!-- 右侧表单部分 -->
                <div class="task-form-right">
              <div class="form-group">
                <label for="location">任务地点</label>
                    <input type="text" id="location" v-model="editingTask.location" placeholder="请输入任务地点（可选）" @click.stop>
                  </div>
                  <div class="form-group">
                    <label for="taskTag">标签</label>
                    <div class="tag-selector">
                      <div class="custom-select" @click.stop>
                        <!-- 传递原生事件对象，内部再显式 stopPropagation，提升可靠性 -->
                        <div class="select-trigger" @click.stop="toggleTagDropdown($event)">
                          <span v-if="editingTask.tag">{{ editingTask.tag }}</span>
                          <span v-else class="placeholder">请选择标签（可选）</span>
                          <i class="material-icons-round">{{ isTagDropdownOpen ? 'arrow_drop_up' : 'arrow_drop_down' }}</i>
                        </div>
                        <div class="select-dropdown" v-show="isTagDropdownOpen">
                          <!-- 所有标签统一显示 -->
                          <div class="dropdown-section">
                            <div class="dropdown-section-title">标签</div>
                            <div class="tag-options">
                              <div class="tag-option" 
                                   v-for="tag in allTags" 
                                   :key="tag" 
                                   @click.stop="selectTag(tag)"
                                   :class="{ 'selected': editingTask.tag === tag }"
                                   @mouseover="onTagHover"
                                   @mouseleave="onTagLeave">
                                <i class="material-icons-round">label</i>
                                <span>{{ tag }}</span>
                                <div class="tag-delete-btn" @click.stop="deleteTag(tag)">
                                  <i class="material-icons-round">close</i>
                                </div>
                              </div>
                            </div>
                          </div>
                          
                          <!-- 添加自定义标签 -->
                          <div class="dropdown-section">
                            <div class="dropdown-section-title">添加新标签</div>
                            <div class="custom-tag-form" v-if="isAddingCustomTag">
                              <input type="text" 
                                     v-model="newCustomTag" 
                                     placeholder="输入新标签名称" 
                                     @click.stop 
                                     @keyup.enter="addCustomTag"
                                     ref="newTagInput">
                              <div class="custom-tag-actions">
                                <button @click.stop="addCustomTag" :disabled="!newCustomTag.trim()" class="custom-tag-btn">
                                  <i class="material-icons-round">check</i>
                                </button>
                                <button @click.stop="cancelAddCustomTag" class="custom-tag-btn">
                                  <i class="material-icons-round">close</i>
                                </button>
                              </div>
                            </div>
                            <div class="add-custom-tag-btn" v-else @click.stop="showCustomTagInput">
                              <i class="material-icons-round">add</i>
                              <span>添加新标签</span>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
              </div>
              <div class="form-group priority-group">
                <label for="priority">优先级</label>
                <div class="priority-selector">
                      <div class="priority-option low" :class="{ active: editingTask.priority === 'low' }" @click.stop="editingTask.priority = 'low'">
                    低
                  </div>
                      <div class="priority-option medium" :class="{ active: editingTask.priority === 'medium' }" @click.stop="editingTask.priority = 'medium'">
                    中
                  </div>
                      <div class="priority-option high" :class="{ active: editingTask.priority === 'high' }" @click.stop="editingTask.priority = 'high'">
                    高
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <div class="task-modal-footer">
              <button class="cancel-btn" @click.stop="closeTaskModal">取消</button>
              <button class="save-btn" @click.stop="saveTask" :disabled="!editingTask.title">
                <span class="btn-text">保存</span>
                <span class="btn-icon"><i class="material-icons-round">check</i></span>
              </button>
            </div>
          </div>
        </transition>
      </div>
    </transition>
    

  </Teleport>
  
  <!-- 任务保存确认模态框 -->
  <Teleport to="body">
    <transition name="modal-fade">
      <div v-if="showConfirmModal" class="confirm-modal-backdrop">
        <transition name="modal-scale">
          <div v-if="showConfirmModal" class="confirm-modal">
            <div class="confirm-modal-header">
              <h3>确认保存任务</h3>
              <i class="material-icons-round close-icon" @click="closeConfirmModal">close</i>
            </div>
            <div class="confirm-modal-body">
              <p>确定要保存以下任务吗？</p>
              <div class="task-summary">
                <div class="summary-column">
                <div class="summary-item">
                  <span class="summary-label">任务标题:</span>
                  <span class="summary-value">{{ editingTask?.title }}</span>
                </div>
                <div class="summary-item">
                  <span class="summary-label">时间:</span>
                  <span class="summary-value">{{ editingTask?.startTime }} - {{ editingTask?.endTime }}</span>
                </div>
                <div class="summary-item">
                  <span class="summary-label">日期:</span>
                  <span class="summary-value">{{ editingTask?.dueDate }}</span>
                </div>
                </div>
                <div class="summary-column">
                <div class="summary-item" v-if="editingTask?.location">
                  <span class="summary-label">地点:</span>
                  <span class="summary-value">{{ editingTask?.location }}</span>
                </div>
                  <div class="summary-item" v-if="editingTask?.tag">
                    <span class="summary-label">标签:</span>
                    <span class="summary-value">{{ editingTask?.tag }}</span>
                  </div>
                <div class="summary-item">
                  <span class="summary-label">优先级:</span>
                  <span class="summary-value">{{ getPriorityText(editingTask?.priority) }}</span>
                  </div>
                </div>
              </div>
            </div>
            <div class="confirm-modal-footer">
              <button class="cancel-btn" @click="closeConfirmModal">取消</button>
              <button class="save-btn" @click="saveTask">
                <span class="btn-text">确认保存</span>
                <span class="btn-icon"><i class="material-icons-round">check</i></span>
              </button>
            </div>
          </div>
        </transition>
      </div>
    </transition>
  </Teleport>
  
  <!-- 添加一个小提示，显示系统当前日期 -->
  <div style="margin-top: 5px; font-size: 12px; color: var(--text-secondary);">
    系统日期: {{ systemDate }}
  </div>
  
  <!-- 一言分类选择菜单 -->
  <Teleport to="body">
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
  </Teleport>
</template>

<script>
import { onMounted, ref, onUnmounted, watch, computed, nextTick, reactive } from 'vue';
import { useRouter } from 'vue-router';
import { useStore } from 'vuex';
import { useWindowState } from '@/composables/useWindowState';
import { useUserAvatar } from '@/composables/useUserAvatar';
import { useSidebarData } from '@/composables/useSidebarData'; // Added import
import ThemeSwitch from '@/components/ui/ThemeSwitch.vue';
import { restoreWindowState } from '@/utils/windowManager';
import taskService from '@/services/taskService';

import timeService from '@/services/timeService'; // 添加timeService导入
import Sortable from 'sortablejs'; // 添加Sortable库导入
import WeatherCard from '@/views/WeatherCard.vue';
// 导入组件
import HabitTrackingCard from '@/views/HabitTrackingCard.vue';
import EfficiencyCard from '@/views/EfficiencyCard.vue'; // + 新增导入
import FutureArrangementsCard from './FutureArrangementsCard.vue'; // 新增导入
// 导入AI嵌入式服务
import { getDashboardSuggestions, clearSuggestionCache, ScenarioType, aiLoadingState } from '@/services/aiEmbeddedService';
import { useMessageBox } from '@/composables/useMessageBox';

export default {
  name: 'DashboardView',
  components: {
    ThemeSwitch,
    WeatherCard,
    HabitTrackingCard,
    EfficiencyCard, // + 新增组件注册
    FutureArrangementsCard // 新增组件注册
  },
  setup() {
    const store = useStore();
    const router = useRouter();
    // 消息框：toast / confirmDialog
    const { toast, confirm: confirmDialog } = useMessageBox();
    
    const sidebarUserName = computed(() => store.state.user ? store.state.user.name : '用户');
    
    // 主题切换状态，使用计算属性与store中的状态保持同步
    const darkMode = computed({
      get: () => store.state.darkMode,
      set: () => {
        store.dispatch('toggleDarkMode');
      }
    });
    
    // 使用窗口状态管理
    const { handleLogout } = useWindowState();
    
    // 初始化用户头像
    const { initUserAvatar } = useUserAvatar();
    initUserAvatar();

    // 初始化侧边栏数据 (邮箱)
    const { userEmail } = useSidebarData();
    
    // 任务相关状态
    const tasks = ref([]);
    const filteredTasks = ref([]);
    const editingTask = ref(null);
    const showTaskModal = ref(false);
    const showConfirmModal = ref(false);
    const activeFilter = ref('all');
    const systemDate = ref('');
    const currentTime = ref('');
    const currentDate = ref('');
    
    // 标签相关状态
    const customTags = ref([]);
    const isAddingCustomTag = ref(false);
    const newCustomTag = ref('');
    const isTagDropdownOpen = ref(false);
    const defaultTags = ['工作任务', '学习成长', '休息时间', '会议讨论'];
    
    // 自定义类别相关状态
    const customCategories = ref([]);
    const isAddingCustomCategory = ref(false);
    const newCustomCategory = ref('');
    
    // 计算所有标签（不再区分系统和自定义）
    const allTags = computed(() => {
      // 获取被删除的默认标签
      const deletedDefaultTags = JSON.parse(localStorage.getItem('deletedDefaultTags') || '[]');
      
      // 过滤掉被删除的默认标签
      const filteredDefaultTags = defaultTags.filter(tag => !deletedDefaultTags.includes(tag));
      
      // 合并过滤后的默认标签和自定义标签，确保没有重复
      const mergedTags = [...new Set([...filteredDefaultTags, ...customTags.value])];
      return mergedTags;
    });
    
    // 定义默认卡片顺序
    const defaultCardOrder = [
      '天气卡片',
      '今日任务',
      '习惯培养追踪',
      'AI智能建议',
      '未来安排',
      '近期效率一览'
    ];
    
    // 用户卡片顺序引用
    const userCardOrder = ref([...defaultCardOrder]);
    
    // 存储用户卡片顺序
    const saveUserCardOrder = (newOrder) => {
      userCardOrder.value = newOrder;
      localStorage.setItem('userCardOrder', JSON.stringify(newOrder));
      console.log('已保存用户卡片顺序:', newOrder);
    };
    
    // 获取用户卡片顺序
    const getUserCardOrder = () => {
      try {
        // 先尝试从新键名获取
        let savedOrder = localStorage.getItem('userCardOrder');
        
        // 如果新键名没有数据，尝试从旧键名获取
        if (!savedOrder) {
          savedOrder = localStorage.getItem('dashboardCardOrder');
          
          // 如果从旧键名获取到了数据，迁移到新键名
          if (savedOrder) {
            console.log('从旧键名迁移卡片顺序数据');
            localStorage.setItem('userCardOrder', savedOrder);
          }
        }
        
        if (savedOrder) {
          try {
            const parsedOrder = JSON.parse(savedOrder);
            userCardOrder.value = parsedOrder;
            console.log('已读取用户卡片顺序:', userCardOrder.value);
            return userCardOrder.value;
          } catch (e) {
            console.error('解析用户卡片顺序失败:', e);
          }
        }
      } catch (e) {
        console.error('读取用户卡片顺序失败:', e);
      }
      
      // 如果没有有效数据或出现错误，返回默认顺序
      return defaultCardOrder;
    };
    
    // 重置用户卡片顺序
    const resetUserCardOrder = () => {
      userCardOrder.value = [...defaultCardOrder];
      // 同时清除新旧两个存储键
      localStorage.removeItem('userCardOrder');
      localStorage.removeItem('dashboardCardOrder');
      console.log('已重置用户卡片顺序为默认值');
      return userCardOrder.value;
    };
    
    // 设置过滤器
    const setFilter = (filter) => {
      activeFilter.value = filter;
      applyFilter();
      
      // DOM操作：添加移除force-active类
      setTimeout(() => {
        // 先移除所有按钮的force-active类
        document.querySelectorAll('.filter-btn').forEach(btn => {
          btn.classList.remove('force-active');
        });
        
        // 给当前选中的按钮添加force-active类
        const activeBtn = document.querySelector(`.filter-btn[data-filter="${filter}"]`);
        if (activeBtn) {
          activeBtn.classList.add('force-active');
        }
      }, 0); // 使用setTimeout确保在下一个事件循环执行，等待Vue更新DOM
    };
    
    // 应用过滤规则
    const applyFilter = () => {
      let filteredList = [];
      
      if (activeFilter.value === 'all') {
        // 全部列表：今天和未来的任务，不显示已过期任务
        const todayStr = timeService.getDateString();
        filteredList = tasks.value.filter(task => task.dueDate >= todayStr || !task.dueDate);
      } else if (activeFilter.value === 'important') {
        // 重要列表：优先级为高的任务
        filteredList = tasks.value.filter(task => task.priority === 'high');
      } else if (activeFilter.value === 'today') {
        // 今日到期：使用timeService获取当前日期
        const targetDate = timeService.getDateString(); // 使用timeService获取当前日期
        filteredList = tasks.value.filter(task => task.dueDate === targetDate);
      } else if (activeFilter.value === 'expired') {
        // 已过期列表：显示所有已过期的任务
        const targetDate = timeService.getDateString(); // 使用timeService获取当前日期
        filteredList = tasks.value.filter(task => task.dueDate < targetDate);
      }
      
      // 隐藏已完成且截止时间超过一天的任务（仅对重要列表应用此规则，不再对已过期列表应用）
      filteredList = filteredList.filter(task => {
        // 如果是已完成的任务且在"重要"列表中
        if (task.completed && activeFilter.value === 'important' && task.priority === 'high') {
          // 获取当前日期
          const currentDate = new Date();
          // 获取任务截止日期
          const dueDate = new Date(task.dueDate);
          // 计算时间差（毫秒）
          const timeDiff = currentDate - dueDate;
          // 如果截止时间超过一天（24小时），则不显示
          return timeDiff < 24 * 60 * 60 * 1000;
        }
        return true;
      });
      
      // 排序任务列表，已完成的任务排在后面
      filteredList.sort((a, b) => {
        // 首先按照完成状态排序
        if (a.completed !== b.completed) {
          return a.completed ? 1 : -1;
        }
        // 然后按照优先级排序（high > medium > low）
        const priorityOrder = { high: 0, medium: 1, low: 2 };
        return priorityOrder[a.priority] - priorityOrder[b.priority];
      });
      
      filteredTasks.value = filteredList;
    };
    
    // 获取今日任务列表
    const fetchTasks = async () => {
      try {
        const todayTasks = await taskService.getTodayTasks();
        tasks.value = todayTasks;
        applyFilter(); // 获取任务后应用过滤器
      } catch (error) {
        console.error('获取今日任务失败:', error);
      }
    };
    
    // 切换任务完成状态
    const toggleTaskCompletion = async (taskId) => {
      try {
        // 使用taskService的toggleTaskCompletion方法
        const updatedTask = await taskService.toggleTaskCompletion(taskId);
        
        // 处理完成时间的记录
        if (updatedTask.completed) {
        // 如果是设置为已完成，记录完成时间
          updatedTask.completedAt = new Date().toISOString();
          await taskService.updateTask(taskId, { completedAt: updatedTask.completedAt });
        } else {
          // 如果是设置为未完成，删除完成时间
          if (updatedTask.completedAt) {
          delete updatedTask.completedAt;
            await taskService.updateTask(taskId, { completedAt: null });
          }
        }
        
        await fetchTasks(); // 重新获取任务列表
      } catch (error) {
        console.error('切换任务状态失败:', error);
      }
    };
    
    // 删除任务
    const deleteTask = async (taskId) => {
      const ok = await confirmDialog('确定要删除这个任务吗？');
      if (ok) {
        try {
          await taskService.deleteTask(taskId);
          await fetchTasks(); // 重新获取任务列表
        } catch (error) {
          console.error('删除任务失败:', error);
        }
      }
    };
    
    // 编辑任务
    const editTask = (task) => {
      editingTask.value = { ...task };
      showTaskModal.value = true;
      
      // 自动聚焦到标题输入框
      setTimeout(() => {
        const titleInput = document.getElementById('taskTitle');
        if (titleInput) {
          titleInput.focus();
        }
      }, 300); // 等待300ms确保模态框渲染完成
    };
    
    // 添加任务
    const addNewTask = () => {
      console.log('添加任务按钮被点击');
      
      // 获取今天的日期字符串 (YYYY-MM-DD)，使用timeService
      const todayStr = timeService.getDateString();
      
      // 初始化一个新任务对象
      editingTask.value = {
        title: '',
        startTime: '09:00',
        endTime: '10:00',
        priority: 'medium',
        completed: false,
        dueDate: todayStr, // 默认到期日期为今天
        location: '', // 初始化地点字段为空
        tag: '' // 初始化标签字段为空
      };
      
      console.log('设置模态框显示状态为true');
      // 确保模态框显示
      showTaskModal.value = true;
      
      // 输出当前模态框状态
      console.log('当前模态框状态:', showTaskModal.value);
      
      // 自动聚焦到标题输入框
      setTimeout(() => {
        const titleInput = document.getElementById('taskTitle');
        if (titleInput) {
          titleInput.focus();
          console.log('自动聚焦到标题输入框');
        }
      }, 300); // 等待300ms确保模态框渲染完成
    };
    
    // 确认保存任务
    const confirmSaveTask = () => {
      // 打开确认模态窗口
      showConfirmModal.value = true;
    };
    
    // 关闭确认模态窗口
    const closeConfirmModal = () => {
      showConfirmModal.value = false;
    };
    
    // 保存任务（新增或编辑）
    const saveTask = async () => {
      try {
        if (editingTask.value.id) {
          // 更新现有任务
          await taskService.updateTask(editingTask.value.id, editingTask.value);
        } else {
          // 添加新任务
          await taskService.addTask(editingTask.value);
        }
        
        // 如果任务有标签且不在allTags中，添加到自定义标签列表
        if (editingTask.value.tag && !allTags.value.includes(editingTask.value.tag)) {
          customTags.value.push(editingTask.value.tag);
          saveCustomTags();
        }
        
        // 关闭模态框并重新获取任务列表
        showConfirmModal.value = false;
        showTaskModal.value = false;
        editingTask.value = null;
        await fetchTasks();
      } catch (error) {
        console.error('保存任务失败:', error);
      }
    };
    
    // 优先级文本映射
    const getPriorityText = (priority) => {
      const map = {
        'high': '高优先级',
        'medium': '中优先级',
        'low': '低优先级'
      };
      return map[priority] || '普通优先级';
    };
    
    // 登出函数
    const logout = async () => {
      try {
        // 清除登录状态
        await store.dispatch('logout');
        // 跳转到登录页面
        router.push('/login');
      } catch (error) {
        console.error('登出失败:', error);
      }
    };
    
    // 页面加载时要执行的代码
    onMounted(() => {
      // 初始化仪表盘列表
      initDashboardCards();
      
      // 初始化拖拽排序
      initSortable();
      
      
      // 更新问候语
      updateGreeting();
      
      // 加载一言
      fetchHitokoto();
      
      // 初始化图表动画
      initChartAnimation();
      
      // 检查卡片是否需要滚动
      checkCardScrolling();
      
      // 监听窗口大小变化
      window.addEventListener('resize', checkCardScrolling);
      
      // 检查是否添加上课提醒任务
      checkLectureTasks();
      

    });
    
    // 在组件挂载时调整窗口大小
    onMounted(async () => {
      // 加载自定义标签
      loadCustomTags();
      
      // 预先加载用户卡片顺序到响应式变量
      console.log('组件挂载时立即加载用户卡片顺序');
      userCardOrder.value = getUserCardOrder();
      
      // 设置系统日期，使用timeService
      systemDate.value = timeService.getDateString();
      
      // 确保窗口状态保持一致
      restoreWindowState();
      
      // 获取今日任务列表
      await fetchTasks();
      
      // 初始化过滤器按钮状态
      setFilter('all'); // 默认选择"全部"过滤器
      
      // 立即初始化拖拽功能，确保卡片顺序在其他功能之前应用
      initSortable();

      // 生成基于时间的问候语
      updateGreeting();
      
      // 初始获取一言
      fetchHitokoto();
      
      // 生成图表动画
      initChartAnimation();
      
      // 生成效率图表
      // generateEfficiencyGrid(); // Original call - TO BE REMOVED
      
      // 更新本周效率分析环形图
      updateEfficiencyDonut();
      
      // 检查卡片滚动状态
      checkCardScrolling();
      
      // 监听窗口大小变化
      window.addEventListener('resize', checkCardScrolling);
      
      // 添加全局点击事件用于关闭标签下拉菜单
      document.addEventListener('click', closeDropdownsOnDocumentClick);
      
      // 更新时间日期
      updateDateTime();
      // 每分钟更新一次时间日期
      const timeInterval = setInterval(updateDateTime, 60000);
      
      // 同步本地加载状态与全局状态
      isLoadingAiSuggestions.value = aiLoadingState.isLoading(ScenarioType.DASHBOARD_SUGGESTION);
      
      // 不再自动加载AI建议，改为检查缓存
      if (!isLoadingAiSuggestions.value && aiSuggestions.value.length === 0) {
        checkAiSuggestions();
      }
      
      // 卸载组件时清除定时器
      onUnmounted(() => {
        clearInterval(timeInterval);
      });
    });

    onUnmounted(() => {
      window.removeEventListener('resize', checkCardScrolling);
      document.removeEventListener('click', closeDropdownsOnDocumentClick);
    });

    // 文档点击事件处理函数，用于关闭下拉菜单
    const closeDropdownsOnDocumentClick = (event) => {
      // 检查点击是否发生在标签选择器区域外
      const tagSelectors = document.querySelectorAll('.tag-selector');
      let isClickedInside = false;
      
      // 检查点击是否在任何一个标签选择器内
      tagSelectors.forEach(selector => {
        if (selector.contains(event.target)) {
          isClickedInside = true;
        }
      });
      
      // 如果点击发生在所有标签选择器区域外，关闭下拉菜单
      if (!isClickedInside) {
        isTagDropdownOpen.value = false;
        isAddingCustomTag.value = false;
      }
    };

    // 生成基于时间的问候语
    const updateGreeting = () => {
      const hour = new Date().getHours();
      const userName = "脾酪氨酸激酶"; // 使用当前用户名
      let greeting = '';
      
      if (hour < 6) {
        greeting = '凌晨好';
      } else if (hour < 9) {
        greeting = '早上好';
      } else if (hour < 12) {
        greeting = '上午好';
      } else if (hour < 14) {
        greeting = '中午好';
      } else if (hour < 17) {
        greeting = '下午好';
      } else if (hour < 19) {
        greeting = '傍晚好';
      } else {
        greeting = '晚上好';
      }
      
      const greetingElement = document.getElementById('greetingText');
      if (greetingElement) {
        greetingElement.textContent = `${greeting}，${userName}`;
      }
    };

    // 获取一言
    let lastFetchTime = 0;
    let fetchInProgress = false;
    
    const fetchHitokoto = () => {
      // 检查是否正在请求中
      if (fetchInProgress) {
        return;
      }
      
      // 检查时间间隔是否足够
      const currentTime = Date.now();
      if (currentTime - lastFetchTime < 500) { // 0.5秒间隔限制
        console.log('请求过于频繁，请稍后再试');
        return;
      }
      
      // 更新最后请求时间
      lastFetchTime = currentTime;
      // 设置请求进行中标志
      fetchInProgress = true;
      
      // 获取当前内容元素
      const hitokotoElement = document.getElementById('hitokoto');
      
      // 先淡出原有内容
      hitokotoElement.style.opacity = '0';
      
      // 添加随机参数避免缓存
      const timestamp = currentTime;
      const randomParam = Math.floor(Math.random() * 1000000);
      
      // 根据用户选择拼接分类参数
      const categoryParam = selectedHitokotoCategories.value.length
        ? selectedHitokotoCategories.value.map(c => `c=${c}`).join('&')
        : 'c=i';
      
      // 请求API
      const url = `https://v1.hitokoto.cn/?encode=json&${categoryParam}&t=${timestamp}-${randomParam}`;
      fetch(url)
        .then(response => {
          if (!response.ok) {
            throw new Error('网络请求失败');
          }
          return response.json();
        })
        .then(data => {
          // 短暂延迟后更新内容并淡入
          setTimeout(() => {
            // 创建一个包含一言内容的容器
            hitokotoElement.innerHTML = `
              <div class="hitokoto-content">
                ${data.hitokoto}
                ${(data.from || data.from_who) ? 
                  `<span class="hitokoto-author">——${data.from || ''}${(data.from && data.from_who) ? ' - ' : ''}${data.from_who || ''}</span>` 
                  : ''}
              </div>
            `;
            
            // 淡入新内容
            hitokotoElement.style.opacity = '1';
          }, 300);
        })
        .catch(err => {
          console.error('获取一言失败，尝试使用备用API:', err);
          
          // 尝试使用备用API，同样添加随机参数
          fetch(`https://international.v1.hitokoto.cn/?encode=json&c=i&c=d&c=k&t=${timestamp}-${randomParam}`)
            .then(response => {
              if (!response.ok) {
                throw new Error('备用API请求失败');
              }
              return response.json();
            })
            .then(data => {
              setTimeout(() => {
                hitokotoElement.innerHTML = `
                  <div class="hitokoto-content">
                    ${data.hitokoto}
                    ${(data.from || data.from_who) ? 
                      `<span class="hitokoto-author">——${data.from || ''}${(data.from && data.from_who) ? ' - ' : ''}${data.from_who || ''}</span>` 
                      : ''}
                  </div>
                `;
                hitokotoElement.style.opacity = '1';
              }, 300);
            })
            .catch(backupErr => {
              // 所有方法都失败，使用默认文本
              console.error('备用API也失败，使用默认文本:', backupErr);
              setTimeout(() => {
                hitokotoElement.textContent = '每一天都是新的开始';
                hitokotoElement.style.opacity = '1';
              }, 300);
            });
        })
        .finally(() => {
          // 无论成功失败，都重置请求状态
          fetchInProgress = false;
        });
    };
    
    // 图表动画
    const initChartAnimation = () => {
      const bars = document.querySelectorAll('.chart-bar');
      bars.forEach(bar => {
        const height = bar.style.height;
        bar.style.height = '0';
        setTimeout(() => {
          bar.style.height = height;
        }, 300);
      });
    };
    
    // 生成效率图表 - TO BE REMOVED
    /*
    const generateEfficiencyGrid = () => {
      const container = document.getElementById('efficiencyGridContainer');
      if (!container) return;
      
      // 清空容器
      container.innerHTML = '';
      
      // 创建网格容器
      const gridDiv = document.createElement('div');
      gridDiv.className = 'efficiency-grid';
      
      // 生成网格单元格 (7行 x 18列 = 126个格子)
      for (let i = 0; i < 126; i++) {
        const cell = document.createElement('div');
        cell.className = 'efficiency-cell';
        
        // 随机生成效率值 (0-4)
        const efficiency = Math.floor(Math.random() * 5);
        const opacity = 0.1 + (efficiency * 0.2); // 0.1, 0.3, 0.5, 0.7, 0.9
        
        cell.style.backgroundColor = `rgba(88, 76, 228, ${opacity})`;
        
        // 添加提示信息
        const date = new Date();
        date.setDate(date.getDate() - (126 - i));
        const dateStr = `${date.getFullYear()}-${date.getMonth() + 1}-${date.getDate()}`;
        const efficiencyPercent = Math.round(opacity * 100);
        
        cell.setAttribute('title', `${dateStr}: ${efficiencyPercent}% 效率`);
        
        // 添加加载动画
        cell.style.opacity = '0';
        cell.style.transform = 'scale(0.8)';
        cell.style.transition = 'all 0.2s ease';
        
        setTimeout(() => {
          cell.style.opacity = '1';
          cell.style.transform = 'scale(1)';
        }, i * 1.5);
        
        gridDiv.appendChild(cell);
      }
      
      // 创建月份标签容器（采用绝对定位）
      const monthLabelsDiv = document.createElement('div');
      monthLabelsDiv.className = 'efficiency-month-labels';
      
      // 月份标签 - 使用绝对定位精确对齐每3列
      const months = ['1月', '2月', '3月', '4月', '5月'];  // 移除了6月
      const monthPositions = [0, 3.5, 7.5, 11.5, 15.5];  // 将2-5月位置左移
      
      months.forEach((month, index) => {
        const monthSpan = document.createElement('span');
        monthSpan.textContent = month;
        monthSpan.style.position = 'absolute';
        // 根据指定列位置设置精确百分比
        const leftPos = (monthPositions[index] / 17 * 100) + '%';  // 17是最后一列的索引，总共18列
        monthSpan.style.left = leftPos;
        monthSpan.style.transform = 'translateX(-50%)';
        monthLabelsDiv.appendChild(monthSpan);
      });
      
      // 创建星期标签容器（采用绝对定位）
      const dayLabelsDiv = document.createElement('div');
      dayLabelsDiv.className = 'efficiency-day-labels';
      
      // 星期标签 - 使用绝对定位精确对齐每2行，稍微下移和右移
      // 7行中需要4个标签：一、三、五、日
      const days = ['一', '三', '五', '日'];
      const dayPositions = [0, 2, 4, 6]; // 对应第1、3、5、7行
      
      days.forEach((day, index) => {
        const daySpan = document.createElement('span');
        daySpan.textContent = day;
        daySpan.style.position = 'absolute';
        // 使用对应行索引计算top位置，稍微下移2%
        const topPos = (dayPositions[index] * (100/7) + 2) + '%';
        daySpan.style.top = topPos;
        // 稍微右移4px
        daySpan.style.left = '4px';
        daySpan.style.transform = 'translateY(-50%)';
        dayLabelsDiv.appendChild(daySpan);
      });
      
      // 将所有元素添加到容器中
      container.appendChild(monthLabelsDiv);
      container.appendChild(dayLabelsDiv);
      container.appendChild(gridDiv);
    };
    */
    
    // 初始化任务点击事件
    const initTaskEvents = () => {
      setTimeout(() => {
        // 删除手动添加的事件监听，因为Vue已经通过@click="toggleTaskCompletion(task.id)"处理了点击事件
        // 这里不再需要额外的DOM操作代码
      }, 500); // 保留延迟以确保DOM已渲染
    };
    
    // 初始化拖拽功能
    const initSortable = () => {
      console.log('开始初始化拖拽功能');
      
      // 移除setTimeout延迟，立即执行初始化以减少闪烁
      try {
        const gridElement = document.getElementById('dashboardGrid');
        console.log('网格元素获取结果:', gridElement ? '成功' : '失败');
        console.log('Sortable库状态:', Sortable ? '已加载' : '未加载');
        
        if (gridElement && Sortable) {
          // 确保天气卡片有card-title元素，用于拖拽
          const weatherCards = gridElement.querySelectorAll('.weather-card-container');
          weatherCards.forEach(card => {
            // 检查是否已有card-title
            if (!card.querySelector('.card-title')) {
              // 创建一个隐藏的card-title元素
              const cardTitle = document.createElement('div');
              cardTitle.className = 'card-title';
              cardTitle.style.position = 'absolute';
              cardTitle.style.top = '0';
              cardTitle.style.left = '0';
              cardTitle.style.width = '100%';
              cardTitle.style.height = '30px';
              cardTitle.style.zIndex = '10';
              cardTitle.style.cursor = 'grab';
              cardTitle.style.opacity = '0';
              
              // 添加span元素和标题文本
              const titleSpan = document.createElement('span');
              titleSpan.textContent = '天气卡片';
              cardTitle.appendChild(titleSpan);
              
              // 添加到卡片开头
              if (card.firstChild) {
                card.insertBefore(cardTitle, card.firstChild);
              } else {
                card.appendChild(cardTitle);
              }
              
              console.log('已为天气卡片添加卡片标题元素');
            }
          });
          
          // 获取用户卡片顺序并立即应用
          const currentOrder = getUserCardOrder();
          if (currentOrder && currentOrder.length > 0) {
            console.log('立即应用用户自定义卡片顺序:', currentOrder);
            // 立即执行重排序
            reorderCards(gridElement, currentOrder);
          }
          
          // 初始化SortableJS
          console.log('初始化Sortable实例');
          const sortable = new Sortable(gridElement, {
            animation: 350, // 动画时长 (毫秒)
            easing: "cubic-bezier(0.64, 0, 0.78, 1)", // 缓动函数
            ghostClass: "sortable-ghost", // 拖拽目标的占位符类名
            chosenClass: "sortable-chosen", // 被选中拖拽项的类名
            dragClass: "sortable-drag", // 正在拖拽中的类名
            handle: ".card-title", // 拖拽手柄
            onStart: function(evt) {
              console.log('开始拖拽卡片');
            },
            onEnd: function(evt) {
              console.log('拖拽结束，新位置:', evt.newIndex);
              // 保存新的顺序
              const newOrder = Array.from(gridElement.children).map(card => {
                const titleSpan = card.querySelector('.card-title span');
                return titleSpan ? titleSpan.textContent : '';
              });
              console.log('保存新卡片顺序:', newOrder);
              
              // 更新用户卡片顺序
              saveUserCardOrder(newOrder);
              
              // 卡片放置动画
              const card = evt.item;
              card.style.transform = "scale(1.03)";
              
              setTimeout(() => {
                card.style.transform = "scale(1)";
                setTimeout(() => {
                  // 不要完全清空transition，而是保留必要的过渡效果
                  card.style.transition = "all 0.3s ease, transform 0.2s ease";
                  
                  // 恢复卡片的hover效果
                  setTimeout(() => {
                    // 触发样式重绘，确保hover效果正常
                    const allCards = document.querySelectorAll('.card');
                    allCards.forEach(c => {
                      c.style.transition = "all 0.3s ease, transform 0.2s ease";
                    });
                  }, 50);
                }, 300);
              }, 100);
            }
          });
          console.log('Sortable实例创建成功');
          
          // 重置布局按钮功能
          const resetBtn = document.getElementById('resetLayout');
          console.log('重置按钮获取结果:', resetBtn ? '成功' : '失败');
          
          if (resetBtn) {
            resetBtn.addEventListener('click', function() {
              console.log('重置布局按钮被点击');
              
              // 重置用户卡片顺序
              const resetOrder = resetUserCardOrder();
              
              // 添加重置动画
              const cards = gridElement.children;
              Array.from(cards).forEach((card, index) => {
                card.style.transition = "transform 0.5s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.3s ease";
                card.style.transform = "scale(0.9)";
                card.style.opacity = "0.5";
                
                setTimeout(() => {
                  card.style.transform = "scale(1)";
                  card.style.opacity = "1";
                }, 300);
              });
              
              console.log('正在重置为默认顺序:', resetOrder);
              
              setTimeout(() => {
                reorderCards(gridElement, resetOrder);
                
                // 重置后的弹回动画
                setTimeout(() => {
                  Array.from(cards).forEach(card => {
                    card.style.transition = "";
                  });
                }, 500);
              }, 500);
            });
            console.log('重置按钮事件绑定成功');
          }
        } else {
          console.error('未找到Sortable.js库或网格元素未正确加载');
          if (!Sortable) console.error('Sortable库未加载，请检查导入');
          if (!gridElement) console.error('未找到网格元素 #dashboardGrid，请检查DOM');
        }
      } catch (error) {
        console.error('初始化拖拽功能时发生错误:', error);
      }
    };
    
    // 根据保存的顺序重新排序卡片
    const reorderCards = (gridElement, order) => {
      if (!gridElement) {
        console.error('重排序卡片失败：未找到网格元素');
        return;
      }
      
      const cards = Array.from(gridElement.children);
      const currentOrder = cards.map(card => {
        const titleSpan = card.querySelector('.card-title span');
        return titleSpan ? titleSpan.textContent : '';
      });
      
      // 如果顺序相同，则不需要重新排序
      if (JSON.stringify(currentOrder) === JSON.stringify(order)) {
        console.log('卡片顺序已是期望顺序，无需重排');
        return;
      }
      
      console.log('当前卡片顺序:', currentOrder);
      console.log('目标卡片顺序:', order);
      
      // 按顺序重新排列卡片
      const orderedCards = [];
      order.forEach(title => {
        const card = cards.find(c => {
          const titleSpan = c.querySelector('.card-title span');
          return titleSpan && titleSpan.textContent === title;
        });
        if (card) {
          orderedCards.push(card);
        } else {
          console.warn(`未找到标题为 "${title}" 的卡片`);
        }
      });
      
      // 将未包含在order中的卡片添加到orderedCards末尾
      cards.forEach(card => {
        const titleSpan = card.querySelector('.card-title span');
        const title = titleSpan ? titleSpan.textContent : '';
        if (!order.includes(title)) {
          orderedCards.push(card);
          console.warn(`卡片 "${title}" 不在指定顺序中，添加到末尾`);
        }
      });
      
      if (orderedCards.length !== cards.length) {
        console.warn(`排序异常：原有卡片数量 ${cards.length}，排序后卡片数量 ${orderedCards.length}`);
      }
      
      // 不使用克隆，而是使用文档片段重新排序，保留事件监听器
      const fragment = document.createDocumentFragment();
      
      // 将卡片按新顺序添加到文档片段
      orderedCards.forEach(card => {
        fragment.appendChild(card);  // 这会从DOM中移除card，然后添加到fragment
      });
      
      // 将文档片段中的所有卡片添加回gridElement
      gridElement.appendChild(fragment);
      
      console.log('卡片重排序完成（保留事件监听器）');
    };

    // 记录修改日志
    const logModification = () => {
      console.log('Dashboard mounted and initialized.');
    };

    // 检测卡片内容是否需要滚动
    const checkCardScrolling = () => {
      // 设置不需要滚动的卡片类型
      const noScrollCards = ['天气卡片', '近期效率一览'];
      
      // 等待DOM更新完成
      setTimeout(() => {
        const cardContents = document.querySelectorAll('.card-content');
        cardContents.forEach(content => {
          const card = content.closest('.card');
          const cardTitle = card.querySelector('.card-title span');
          
          if (cardTitle && noScrollCards.includes(cardTitle.textContent.trim())) {
            // 对指定类型的卡片直接添加no-scroll类
            content.classList.add('no-scroll');
          } else {
            // 对其他卡片，检查内容高度是否需要滚动
            if (content.scrollHeight <= content.clientHeight) {
              content.classList.add('no-scroll');
            } else {
              content.classList.remove('no-scroll');
            }
          }
        });
      }, 300); // 延迟执行以确保内容已完全渲染
    };
    
    // 更新本周效率分析环形图
    const updateEfficiencyDonut = () => {
      // 空函数，不执行任何操作，避免报错
      console.log('效率分析卡片已被禁用');
    };
    
    // 关闭任务模态框
    const closeTaskModal = () => {
      showTaskModal.value = false;
      
      // 短暂延迟后清空编辑中的任务数据
      setTimeout(() => {
        editingTask.value = null;
      }, 300);
    };
    
    // 显示时间选择器
    const showTimePickerOnClick = (event) => {
      // 获取输入元素
      const input = event.target;
      
      // 聚焦输入框
      input.focus();
      
      // 尝试用多种方法打开时间选择器
      try {
        // 方法1: 使用showPicker API (较新的浏览器支持)
        if (typeof input.showPicker === 'function') {
          input.showPicker();
          return;
        }
        
        // 方法2: 模拟点击
        // 某些浏览器会在这个区域显示时间选择器图标
        const rect = input.getBoundingClientRect();
        const clickEvent = new MouseEvent('click', {
          bubbles: true,
          cancelable: true,
          view: window,
          clientX: rect.right - 10, // 右侧偏移10px位置(通常是图标位置)
          clientY: rect.top + rect.height / 2
        });
        input.dispatchEvent(clickEvent);
      } catch (e) {
        console.error('无法打开时间选择器:', e);
      }
    };
    
    // 显示日期选择器
    const showDatePickerOnClick = (event) => {
      // 获取输入元素
      const input = event.target;
      
      // 聚焦输入框
      input.focus();
      
      // 尝试用多种方法打开日期选择器
      try {
        // 方法1: 使用showPicker API (较新的浏览器支持)
        if (typeof input.showPicker === 'function') {
          input.showPicker();
          return;
        }
        
        // 方法2: 模拟点击日期选择器图标位置
        const rect = input.getBoundingClientRect();
        const clickEvent = new MouseEvent('click', {
          bubbles: true,
          cancelable: true,
          view: window,
          clientX: rect.right - 10, // 右侧偏移10px位置(通常是图标位置)
          clientY: rect.top + rect.height / 2
        });
        input.dispatchEvent(clickEvent);
      } catch (e) {
        console.error('无法打开日期选择器:', e);
      }
    };

    // 判断任务是否过期
    const isTaskExpired = (task) => {
      if (!task.dueDate) return false;
      
      const todayStr = timeService.getDateString();
      
      // 将日期字符串直接比较，避免时区问题
      return task.dueDate < todayStr;
    };

    // 判断任务是否为今日任务
    const isTodayTask = (task) => {
      if (!task.dueDate) return false;
      
      return timeService.isToday(task.dueDate);
    };

    // 测试日期比较函数
    const isBeforeToday = (dateStr) => {
      const todayStr = timeService.getDateString();
      return dateStr < todayStr;
    };
    
    // 更新时间和日期
    const updateDateTime = () => {
      const now = new Date();
      
      // 更新时间 - 格式：HH:MM
      const hours = now.getHours().toString().padStart(2, '0');
      const minutes = now.getMinutes().toString().padStart(2, '0');
      currentTime.value = `${hours}:${minutes}`;
      
      // 更新日期 - 格式：YYYY年MM月DD日 星期几
      const year = now.getFullYear();
      const month = now.getMonth() + 1;
      const date = now.getDate();
      const weekdays = ['日', '一', '二', '三', '四', '五', '六'];
      const weekday = weekdays[now.getDay()];
      currentDate.value = `${year}年${month}月${date}日 星期${weekday}`;
    };
    
    // 切换标签下拉菜单
    const toggleTagDropdown = (event) => {
      // 明确阻止冒泡，确保不会被全局 click 立即关闭
      if (event) {
        event.stopPropagation();
      }

      isTagDropdownOpen.value = !isTagDropdownOpen.value;
      
      // 如果正在添加自定义标签，取消
      if (isTagDropdownOpen.value === false) {
        isAddingCustomTag.value = false;
        newCustomTag.value = '';
      }
    };
    
    // 选择标签
    const selectTag = (tag) => {
      editingTask.value.tag = tag;
      toggleTagDropdown();
    };
    
    // 删除标签
    const deleteTag = async (tag) => {
      const ok = await confirmDialog(`确定要删除"${tag}"标签吗？`);
      if (ok) {
        // 无论是默认标签还是自定义标签，都在customTags中处理
        // 若删除的是默认标签，将它添加到被删除的默认标签列表中
        if (defaultTags.includes(tag)) {
          // 记录被删除的默认标签
          let deletedDefaultTags = JSON.parse(localStorage.getItem('deletedDefaultTags') || '[]');
          if (!deletedDefaultTags.includes(tag)) {
            deletedDefaultTags.push(tag);
            localStorage.setItem('deletedDefaultTags', JSON.stringify(deletedDefaultTags));
          }
        } else {
          // 如果是自定义标签，直接从customTags中移除
          const index = customTags.value.indexOf(tag);
          if (index > -1) {
            customTags.value.splice(index, 1);
            saveCustomTags();
          }
        }
        
        // 如果当前编辑的任务使用了这个标签，清除它
        if (editingTask.value && editingTask.value.tag === tag) {
          editingTask.value.tag = '';
        }
      }
    };
    
    // 标签悬停处理
    const onTagHover = (event) => {
      const tagElement = event.currentTarget;
      tagElement.classList.add('tag-expanded');
    };
    
    // 标签离开悬停处理
    const onTagLeave = (event) => {
      const tagElement = event.currentTarget;
      tagElement.classList.remove('tag-expanded');
    };
    
    // 显示自定义标签输入框
    const showCustomTagInput = () => {
      isAddingCustomTag.value = true;
      newCustomTag.value = '';
      // 输入框聚焦
      setTimeout(() => {
        const tagInput = document.querySelector('.custom-tag-form input');
        if (tagInput) {
          tagInput.focus();
        }
      }, 100);
    };
    
    // 添加自定义标签
    const addCustomTag = () => {
      const tagValue = newCustomTag.value.trim();
      if (tagValue && !customTags.value.includes(tagValue)) {
        customTags.value.push(tagValue);
        editingTask.value.tag = tagValue; // 自动选择新添加的标签
        saveCustomTags();
        toggleTagDropdown(); // 关闭下拉菜单
      } else {
        // 如果标签已存在，只选择不关闭
        if (tagValue && customTags.value.includes(tagValue)) {
          editingTask.value.tag = tagValue;
          toggleTagDropdown();
        }
      }
      isAddingCustomTag.value = false;
    };
    
    // 取消添加自定义标签
    const cancelAddCustomTag = () => {
      isAddingCustomTag.value = false;
    };
    
    // 保存自定义标签到本地存储
    const saveCustomTags = () => {
      localStorage.setItem('customTags', JSON.stringify(customTags.value));
    };
    
    // 加载自定义标签
    const loadCustomTags = () => {
      const savedTags = localStorage.getItem('customTags');
      if (savedTags) {
        customTags.value = JSON.parse(savedTags);
      }
    };
    
    // 添加计算剩余时间的函数
    const getRemainingTimeText = (completedAt) => {
      if (!completedAt) return ''; // 不显示任何内容
      
      const completedDate = new Date(completedAt);
      const currentDate = new Date();
      const twentyFourHoursInMs = 24 * 60 * 60 * 1000;

      // 检查是否已完成超过24小时
      if (currentDate.getTime() - completedDate.getTime() > twentyFourHoursInMs) {
        return '建议移除';
      }
      
      return ''; // 未超过24小时，不显示
    };

    // 新增一个辅助函数，用于模板中的v-if，使其更清晰
    const shouldShowRemoveSoonLabel = (completedAt) => {
      return getRemainingTimeText(completedAt) === '建议移除';
    };
    
    // 对应习惯培养追踪卡片的数据和方法
    const habits = ref([]);
    const expandedHabitId = ref(null);
    const showAddHabitModal = ref(false);
    const newHabit = ref({
      name: '',
      icon: 'check_circle',
      description: '',
      frequency: 'daily',
      category: 'health'
    });
    // 可选的习惯图标列表
    const habitIcons = ref([
      'self_improvement', 'fitness_center', 'directions_run', 'water_drop', 
      'menu_book', 'school', 'psychology', 'code', 'work', 'volunteer_activism',
      'bedtime', 'brush', 'local_cafe', 'music_note', 'palette'
    ]);
    // 可选的习惯类别列表
    const habitCategories = ref([
      { value: 'health', text: '健康' },
      { value: 'learning', text: '学习' },
      { value: 'work', text: '工作' }
    ]);
    // 可选的习惯频率列表
    const habitFrequencies = ref([
      { value: 'daily', text: '每天' },
      { value: 'workdays', text: '工作日' },
      { value: 'weekly', text: '每周' }
    ]);


    
    // 选择习惯类别
    const selectCategory = (value) => {
      newHabit.value.category = value;
      isCategoryDropdownOpen.value = false;
    };
    
    // 选择习惯频率
    const selectFrequency = (value) => {
      newHabit.value.frequency = value;
      isFrequencyDropdownOpen.value = false;
    };

    // 显示添加习惯模态框
    // const showAddHabitModal = ref(false); // 删除重复声明，该变量已在第2244行声明
    
    // AI建议相关状态
    const aiSuggestions = ref([]);
    // isLoadingAiSuggestions 现在与全局状态同步
    const isLoadingAiSuggestions = ref(aiLoadingState.isLoading(ScenarioType.DASHBOARD_SUGGESTION));
    
    // 检查是否有缓存的AI建议
    const checkAiSuggestions = async () => {
      try {
        // 首先检查全局加载状态
        if (aiLoadingState.isLoading(ScenarioType.DASHBOARD_SUGGESTION)) {
          // 如果全局状态显示正在加载，则同步本地状态
          isLoadingAiSuggestions.value = true;
          console.log('检测到全局加载状态为true，同步本地状态');
          return; // 不要进行缓存检查，等待正在进行的请求完成
        }
        
        // 仅获取缓存内容，forceRefresh参数设置为false确保不会触发API请求
        const suggestions = await getDashboardSuggestions(false);
        if (suggestions && suggestions.length > 0) {
          aiSuggestions.value = suggestions;
          console.log('已加载缓存的仪表盘AI建议');
        } else {
          console.log('无缓存的仪表盘AI建议，等待用户手动生成');
        }
      } catch (error) {
        console.error('检查AI建议缓存失败:', error);
      }
    };
    
    // 加载AI建议 - 用于刷新按钮，强制刷新
    const loadAiSuggestions = async () => {
      try {
        // 设置本地和全局加载状态
        isLoadingAiSuggestions.value = true;
        aiLoadingState.setLoading(ScenarioType.DASHBOARD_SUGGESTION, true);
        
        // 清空当前建议，确保 UI 显示加载状态而不是旧内容
        aiSuggestions.value = [];
        
        // 等待一帧以确保 UI 更新
        await new Promise(resolve => requestAnimationFrame(resolve));
        
        // 强制刷新建议
        const newSuggestions = await getDashboardSuggestions(true);
        
        // 更新建议内容
        aiSuggestions.value = newSuggestions;
        
        console.log('已加载新的AI建议，条数:', newSuggestions.length);
      } catch (error) {
        console.error('加载AI建议失败:', error);
        aiSuggestions.value = [
          {
            title: "建议加载失败",
            content: "无法获取AI建议，请稍后再试。"
          }
        ];
      } finally {
        // 关闭本地和全局加载状态
        isLoadingAiSuggestions.value = false;
        aiLoadingState.setLoading(ScenarioType.DASHBOARD_SUGGESTION, false);
      }
    };
    
    // 清空AI建议
    const clearAiSuggestions = () => {
      // 清空建议数组
      aiSuggestions.value = [];
      // 清除缓存
      clearSuggestionCache(ScenarioType.DASHBOARD_SUGGESTION);
      console.log('已清空仪表盘AI建议');
    };
    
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
    ];

    // 已选分类
    const selectedHitokotoCategories = ref([]);

    // 右键菜单状态
    const hitokotoMenu = reactive({ open: false, x: 0, y: 0 });

    // 初始化分类
    const initHitokotoCategories = () => {
      const saved = localStorage.getItem('hitokotoCategories');
      if (saved) {
        try {
          selectedHitokotoCategories.value = JSON.parse(saved);
        } catch (_) {
          selectedHitokotoCategories.value = ['i', 'd', 'k'];
        }
      } else {
        selectedHitokotoCategories.value = ['i', 'd', 'k'];
      }
    };

    initHitokotoCategories();

    // 打开菜单
    const openHitokotoMenu = (e) => {
      hitokotoMenu.x = e.pageX;
      hitokotoMenu.y = e.pageY;
      hitokotoMenu.open = true;
      document.addEventListener('click', closeHitokotoMenuOnce);
    };

    // 关闭菜单
    const closeHitokotoMenu = () => {
      hitokotoMenu.open = false;
    };

    // 单次关闭帮助函数
    const closeHitokotoMenuOnce = () => {
      closeHitokotoMenu();
      document.removeEventListener('click', closeHitokotoMenuOnce);
    };

    // 切换分类
    const toggleHitokotoCategory = (code) => {
      const idx = selectedHitokotoCategories.value.indexOf(code);
      if (idx > -1) {
        selectedHitokotoCategories.value.splice(idx, 1);
      } else {
        selectedHitokotoCategories.value.push(code);
      }
      localStorage.setItem('hitokotoCategories', JSON.stringify(selectedHitokotoCategories.value));
    };
    
    return {
      logout,
      fetchHitokoto,
      logModification,
      darkMode,
      tasks,
      filteredTasks,
      editingTask,
      showTaskModal,
      showConfirmModal,
      fetchTasks,
      toggleTaskCompletion,
      deleteTask,
      editTask,
      addNewTask,
      confirmSaveTask,
      saveTask,
      getPriorityText,
      setFilter,
      applyFilter,
      closeTaskModal,
      closeConfirmModal,
      showTimePickerOnClick,
      showDatePickerOnClick,
      isTaskExpired,
      isTodayTask,
      systemDate,
      isBeforeToday,
      currentTime,
      currentDate,
      // 标签相关
      customTags,
      isAddingCustomTag,
      newCustomTag,
      showCustomTagInput,
      addCustomTag,
      cancelAddCustomTag,
      isTagDropdownOpen,
      toggleTagDropdown,
      selectTag,
      deleteTag,
      onTagHover,
      onTagLeave,
      allTags,
      getRemainingTimeText,

      // AI建议相关
      aiSuggestions,
      isLoadingAiSuggestions,
      loadAiSuggestions,
      clearAiSuggestions,
      shouldShowRemoveSoonLabel, // 暴露新函数
      sidebarUserName,
      userEmail,

      /* 一言分类相关 */
      hitokotoCategoriesAll,
      selectedHitokotoCategories,
      hitokotoMenu,
      openHitokotoMenu,
      closeHitokotoMenu,
      toggleHitokotoCategory,
    };
  }
};
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap');
@import url('https://fonts.googleapis.com/icon?family=Material+Icons+Round');
/* 删除原来的habits.css导入 */
/* @import '../assets/habits.css'; */

/* Dashboard基础变量与样式 */
:root {
  --primary-color: #584CE4;
  --primary-color-light: rgba(88, 76, 228, 0.2);
  --primary-color-dark: #4239B8;
  --primary-color-rgb: 88, 76, 228;
  --accent-color: #4CAF50;
  --accent-color-light: rgba(76, 175, 80, 0.2);
  --text-color-primary: #333;
  --text-color-secondary: #777;
  --text-tertiary: #777; /* 将其设置为#777，与要求一致 */
  --bg-color: white;
  --card-bg-subtle: rgba(240, 242, 245, 0.7);
  --card-bg-color: #F0F2F5; /* 卡片背景色，与HTML示例保持一致 */
  --sidebar-width: 240px;
  --sidebar-collapsed-width: 55px; /* 从 60px 修改为 55px */
  --card-radius: 16px;
  --border-radius: 12px;
  --shadow-soft: 0 8px 16px rgba(0, 0, 0, 0.05);
  --transition-speed: 0.3s;
  --app-width: 1280px;
  --app-height: 800px;
}

/* 移除其他全局样式设置，只保留必要的app-container样式 */
.app-container {
  background-color: #ffffff;
  border-radius: var(--border-radius);
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.08);
  display: flex;
  overflow: hidden;
  position: fixed;
  opacity: 1; /* 始终保持不透明 */
  /* 占据整个窗口空间 */
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  width: 100vw;
  height: 100vh;
  margin: 0;
  padding: 0;
  border: none;
  z-index: 9999;
}

/* 侧边栏样式 */
.sidebar {
  width: var(--sidebar-collapsed-width);
  transition: width var(--transition-speed) cubic-bezier(0.4, 0, 0.2, 1);
  height: 100%;
  background-color: white;
  display: flex;
  flex-direction: column;
  border-right: 1px solid rgba(0, 0, 0, 0.05);
  overflow: hidden;
  padding: 12px 0;
  position: relative;
  z-index: 2;
  margin-right: 0; /* 移除负边距 */
}

/* 保留hover状态样式作为备用，但主要由全局样式控制 */
.sidebar:hover {
  width: var(--sidebar-width);
}

.logo-container {
  display: flex;
  align-items: center;
  padding: 16px;
  margin-bottom: 8px;
  white-space: nowrap;
}

.logo-icon {
  width: 32px;
  height: 32px;
  min-width: 32px;
  background-color: var(--primary-color);
  opacity: 0.8;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
  color: white;
  font-size: 18px;
}

.logo-text {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-color);
  opacity: 0;
  transform: translateX(-20px);
  transition: all var(--transition-speed) cubic-bezier(0.4, 0, 0.2, 1);
}

.sidebar:hover .logo-text {
  opacity: 1;
  transform: translateX(0);
}

.user-profile {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  margin-bottom: 16px;
  white-space: nowrap;
}

.user-avatar {
  width: 40px;
  height: 40px;
  min-width: 40px;
  background-color: var(--primary-color);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 18px;
  font-weight: bold;
  margin-right: 10px;
  margin-left: -6px; /* 稍微左移用户头像 */
}

.user-info {
  display: flex;
  flex-direction: column;
  opacity: 0;
  transform: translateX(-20px);
  transition: all var(--transition-speed) cubic-bezier(0.4, 0, 0.2, 1);
}

.sidebar:hover .user-info {
  opacity: 1;
  transform: translateX(0);
}

.user-name {
  font-weight: 600;
  font-size: 16px;
}

.user-email {
  color: var(--text-secondary);
  font-size: 12px;
}

.nav-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 0 8px;
  overflow-y: auto;
  justify-content: space-evenly;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: 8px 10px;
  border-radius: 8px;
  color: var(--text-color);
  margin-bottom: 3px;
  font-size: 13px;
  cursor: pointer;
  transition: background-color 0.2s ease;
  white-space: nowrap;
  overflow: hidden;
  text-decoration: none;
}

.nav-item:hover {
  background-color: rgba(88, 76, 228, 0.05);
}

.nav-item.active {
  background-color: var(--primary-color);
  color: white;
}

.nav-icon {
  font-size: 18px;
  min-width: 18px;
  margin-right: 12px;
  margin-left: 3px; /* 略微右移功能区图标 */
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-text {
  opacity: 0;
  transform: translateX(-20px);
  transition: all var(--transition-speed) cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 500;
  font-size: 13px;
}

.sidebar:hover .nav-text {
  opacity: 1;
  transform: translateX(0);
}

.bottom-nav {
  margin-top: auto;
  padding: 12px 8px;
  border-top: 1px solid rgba(0, 0, 0, 0.05);
}

.bottom-nav .nav-item {
  padding: 8px 10px;
}

.bottom-nav .nav-icon {
  margin-left: 2.5px; /* 从6px改为2.5px，调整底部图标位置 */
}

.bottom-nav .nav-item:last-child {
  color: #e74c3c;
}

/* 主内容区样式 */
.main-container {
  flex: 1;
  padding: 20px 20px; /* 统一左右内边距为相同的值 */
  height: 100%;
  overflow-y: auto;
  opacity: 1; /* 确保始终不透明 */
  background-color: var(--bg-color);
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 0 18px 0;
}

.page-title {
  font-size: 22px;
  font-weight: 600;
  color: var(--text-color);
}

.search-container {
  display: flex;
  align-items: center;
  background-color: var(--card-bg-color); /* 使用与卡片相同的背景色 */
  border-radius: 14px;
  padding: 5px 12px;
  width: 220px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03);
}

.search-container input {
  border: none;
  outline: none;
  background: transparent;
  width: 100%;
  font-size: 13px;
  padding: 3px 0;
  color: var(--text-color);
}

.search-container input::placeholder {
  color: #aaa;
}

.user-status {
  width: 32px;
  height: 32px;
  background-color: var(--primary-color);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(88, 76, 228, 0.2);
}

/* 欢迎区域样式 */
.welcome-section {
  margin-bottom: 20px;
}

.welcome-title {
  font-size: 22px;
  font-weight: 600;
  margin-bottom: 6px;
  color: var(--text-color);
}

.welcome-subtitle {
  font-size: 14px;
  color: var(--text-secondary); /* 使用--text-secondary (#777)替代--text-tertiary */
  cursor: pointer;
  transition: opacity 0.5s ease, transform 0.3s ease, color 0.3s ease, box-shadow 0.3s ease, background-color 0.3s ease;
  position: relative;
  display: inline-block;
  padding: 2px 6px;
  border-radius: 8px;
  margin-left: 0px; /* 从-6px调整为0px，略微右移 */
}

.welcome-subtitle:hover {
  transform: scale(1.02);
  color: var(--primary-color);
  background-color: rgba(88, 76, 228, 0.05);
  box-shadow: 0 2px 6px rgba(88, 76, 228, 0.08);
}

.welcome-subtitle:active {
  transform: scale(0.98);
  box-shadow: 0 1px 3px rgba(88, 76, 228, 0.1);
}

/* 卡片网格布局 */
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 14px; /* 从10px增加到14px，增大卡片间距 */
  margin-top: 16px; /* 从24px减小到16px，使卡片区域上移 */
  transition: all 0.3s ease;
  /* 移除width约束，让卡片充分利用空间 */
  width: 100%;
  margin-left: 0;
  margin-right: 0;
  position: relative; /* 添加相对定位，确保拖拽过程中位置正确 */
  min-height: 350px; /* 保证容器最小高度，避免拖拽时布局塌陷 */
}

/* 添加卡片容器样式 */
.card {
  background-color: var(--card-bg-color); /* 使用浅灰色背景 */
  border-radius: 14px;
  padding: 14px; /* 从16px减小到14px，增加内容显示区域 */
  box-shadow: none; /* 移除默认阴影 */
  transition: all 0.3s ease, transform 0.2s ease; /* 添加transform过渡效果 */
  animation: fadeIn 0.5s ease forwards;
  opacity: 0;
  height: calc(46.3vh); /* 窗口高度的0.463倍 */
  display: flex;
  flex-direction: column;
  grid-column: span 2; /* 默认小卡片占2列 */
  overflow: hidden; /* 修改为hidden，让内部content区域处理滚动 */
  user-select: none; /* 防止拖拽时文本被选中 */
  position: relative; /* 为卡片添加相对定位 */
  z-index: 1; /* 基础层级 */
}

.card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(88, 76, 228, 0.1); /* 只在悬浮时显示阴影 */
  z-index: 2; /* 悬浮时提高层级 */
}

.card-large {
  grid-column: span 4; /* 在6列网格中占4列，小卡片占2列 */
}

.card-title {
  font-size: 15px; /* 从16px减小到15px */
  font-weight: 600;
  margin-bottom: 14px; /* 从16px减少到14px */
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: grab;
  padding: 5px;
  margin: -5px;
  margin-bottom: 15px;
  border-radius: 8px;
  user-select: none; /* 防止文本选择 */
  position: relative; /* 为指示器添加定位上下文 */
}

.card-title:hover {
  background-color: rgba(88, 76, 228, 0.08); /* 增强悬浮时的视觉效果 */
}

.card-title:active {
  cursor: grabbing;
}

.card-title .icon {
  width: 24px; /* 从26px减小到24px */
  height: 24px; /* 从26px减小到24px */
  background-color: rgba(88, 76, 228, 0.1);
  border-radius: 7px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary-color);
}

.card-title .icon i {
  font-size: 16px;
}

/* 调整卡片内容滚动区域 */
.card-content {
  flex: 1;
  overflow-y: auto; /* 默认启用垂直滚动 */
  overflow-x: hidden; /* 移除左右滚动条 */
  padding-right: 5px;
  margin-top: 8px; /* 从10px减小到8px */
}

/* 当内容高度不足时隐藏滚动条 */
.card-content.no-scroll {
  overflow-y: hidden !important;
}

/* 强制本周概览卡片永远不显示滚动条 */
.week-overview-card .card-content,
.week-overview-card:hover .card-content {
  overflow-y: hidden !important;
  overflow: hidden !important;
}

/* 优化滚动条样式，使其更细更轻 */
.card-content::-webkit-scrollbar {
  width: 3px; /* 从4px减小到3px */
  opacity: 0;
  transition: opacity 0.3s ease;
}

.card-content::-webkit-scrollbar-thumb {
  background: rgba(88, 76, 228, 0.15); /* 降低默认不透明度 */
  border-radius: 3px;
}

.card:hover .card-content::-webkit-scrollbar-thumb {
  background: rgba(88, 76, 228, 0.3); /* 悬浮时增加不透明度 */
}

.card-content::-webkit-scrollbar-thumb:hover {
  background: rgba(88, 76, 228, 0.4); /* 进一步增加不透明度 */
}

/* 任务列表样式 */
.task-list {
  min-height: 200px; /* 确保有最小高度，即使没有任务 */
  width: 100%; /* 确保宽度充满父容器 */
  /* 移除所有可能的滚动属性 */
  overflow: visible;
  max-height: none;
}

.task-item {
  display: flex;
  align-items: center;
  padding: 12px 15px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  transition: background-color 0.2s ease;
  cursor: default;
}

.dark-mode .task-item {
  border-bottom-color: rgba(255, 255, 255, 0.05); /* 暗黑模式下的分割线颜色 */
  background-color: transparent; /* 确保暗黑模式下也是透明背景 */
}

.task-item:hover {
  background-color: rgba(88, 76, 228, 0.03); /* 鼠标悬浮时背景颜色轻微变化 */
}

.dark-mode .task-item:hover {
  background-color: rgba(88, 76, 228, 0.05); /* 暗黑模式下悬浮颜色略深一些 */
}

.task-item:last-child {
  margin-bottom: 0;
  border-bottom: none; /* 最后一个任务项不需要底部分割线 */
}

.task-check {
  width: 16px; /* 从18px减小到16px */
  height: 16px; /* 从18px减小到16px */
  border-radius: 4px; /* 从5px减小到4px */
  border: 2px solid var(--primary-color);
  margin-right: 12px; /* 从15px减小到12px */
  cursor: pointer;
  transition: all 0.2s ease;
  flex-shrink: 0; /* 防止复选框被压缩 */
}

.task-check.checked {
  background-color: var(--primary-color);
}

.task-content {
  flex: 1;
  min-width: 0; /* 确保内容可以正确折叠 */
}

.task-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 5px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis; /* 添加省略号，以防标题过长 */
}

.task-detail {
  font-size: 12px;
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 4px;
}

.task-time, .task-location, .task-date {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: var(--text-secondary);
}

.task-time {
  color: var(--primary-color);
}

.task-location {
  color: #4caf50; /* 使用绿色显示地点，与地图标记颜色相符 */
}

/* 新添加的右侧容器样式 */
.task-right-container {
  display: flex;
  align-items: center;
  margin-left: auto;
  transition: all 0.3s ease;
}

/* 优先级标签样式微调 */
.task-priority {
  padding: 2px 8px;
  font-size: 10px;
  border-radius: 4px;
  margin-right: 0; /* 默认不需要右边距 */
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  white-space: nowrap; /* 防止文本换行 */
}

.task-priority.high {
  background-color: rgba(243, 66, 66, 0.1);
  color: #f34242;
}

.task-priority.medium {
  background-color: rgba(244, 167, 50, 0.1);
  color: #f4a732;
}

.task-priority.low {
  background-color: rgba(76, 175, 80, 0.1);
  color: #4caf50;
}

/* 任务操作按钮容器 */
.task-actions {
  display: flex;
  align-items: center;
  gap: 4px;
  opacity: 0; /* 默认隐藏 */
  width: 0; /* 默认宽度为0 */
  overflow: hidden;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  transform: translateX(10px); /* 初始位置向右偏移 */
}

/* 当鼠标悬浮在任务项上时显示操作按钮 */
.task-item:hover .task-actions {
  opacity: 1;
  width: 56px; /* 展开到足够显示两个按钮的宽度 */
  margin-left: 8px; /* 添加左边距 */
  transform: translateX(0); /* 恢复到正常位置 */
}

/* 当显示操作按钮时，给优先级添加右边距 */
.task-item:hover .task-priority {
  transform: translateX(-8px); /* 向左偏移，给操作按钮腾出空间 */
}

.task-action-btn {
  font-size: 16px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s ease;
  opacity: 0.7;
}

.task-action-btn:hover {
  color: var(--primary-color);
  opacity: 1;
  transform: scale(1.1);
}

/* 任务进度区域样式 */
.task-progress {
  margin-bottom: 14px;
}

.progress-stats {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.stat-item {
  text-align: center;
  flex: 1;
}

.stat-value {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-color);
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.progress-bar-container {
  height: 6px;
  background-color: rgba(88, 76, 228, 0.1);
  border-radius: 3px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background-color: var(--primary-color);
  border-radius: 3px;
  transition: width 0.5s ease;
}

/* 任务过滤器样式 */
.task-filter {
  display: flex;
  margin-bottom: 14px;
  gap: 8px;
}

.filter-btn {
  padding: 4px 10px;
  font-size: 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
  background-color: rgba(88, 76, 228, 0.05);
  color: var(--text-secondary);
  position: relative;
  overflow: hidden;
}

.filter-btn::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  width: 0%;
  height: 2px;
  background-color: var(--primary-color);
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  transform: translateX(-50%);
}

.filter-btn:hover {
  background-color: rgba(88, 76, 228, 0.1);
  color: var(--text-color);
}

.filter-btn:hover::after {
  width: 40%;
}

.filter-btn.active {
  color: var(--primary-color) !important;
  background-color: rgba(88, 76, 228, 0.15) !important;
  font-weight: 600 !important;
  transform: translateY(-1px) !important;
  box-shadow: 0 2px 4px rgba(88, 76, 228, 0.15) !important;
}

.filter-btn.active::after {
  width: 80%;
}

/* 强制激活样式类，确保能覆盖其它样式 */
.filter-btn.force-active {
  color: var(--primary-color) !important;
  background-color: rgba(88, 76, 228, 0.15) !important;
  font-weight: 600 !important;
  transform: translateY(-1px) !important;
  box-shadow: 0 2px 4px rgba(88, 76, 228, 0.15) !important;
}

.filter-btn.force-active::after {
  width: 80% !important;
}

/* 添加任务按钮 */
.add-task-btn {
  margin-top: 16px;
  padding: 8px 0;
  border-radius: 6px;
  background-color: rgba(88, 76, 228, 0.08);
  color: var(--primary-color);
  text-align: center;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.add-task-btn:hover {
  background-color: rgba(88, 76, 228, 0.12);
}

/* AI建议卡片样式 */
.ai-suggestion {
  background-color: rgba(88, 76, 228, 0.05);
  border-radius: 8px; /* 从10px减小到8px */
  padding: 12px; /* 从15px减小到12px */
  margin-bottom: 12px; /* 从15px减小到12px */
  position: relative;
}

.ai-suggestion:last-child {
  margin-bottom: 0;
}

.ai-icon {
  position: absolute;
  top: 12px; /* 从15px减小到12px */
  left: 12px; /* 从15px减小到12px */
  width: 22px; /* 从24px减小到22px */
  height: 22px; /* 从24px减小到22px */
  background-color: var(--primary-color);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 11px; /* 从12px减小到11px */
  font-weight: bold;
}

.ai-content {
  padding-left: 32px; /* 从36px减小到32px */
}

.ai-title {
  font-weight: 600;
  margin-bottom: 4px; /* 从6px减小到4px */
  font-size: 13px; /* 从14px减小到13px */
}

.ai-text {
  color: var(--text-secondary);
  font-size: 12px; /* 从13px减小到12px */
  line-height: 1.4; /* 从1.5减小到1.4 */
}

/* 日历卡片样式 */
.calendar-widget {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px; /* 从6px减小到4px */
  margin-top: 10px; /* 从15px减小到10px */
}

.calendar-day {
  text-align: center;
  padding: 4px 0; /* 从6px减小到4px */
}

.day-name {
  font-size: 11px; /* 从12px减小到11px */
  color: var(--text-secondary);
  margin-bottom: 4px; /* 从5px减小到4px */
}

.day-number {
  font-size: 13px; /* 从14px减小到13px */
  width: 26px; /* 从28px减小到26px */
  height: 26px; /* 从28px减小到26px */
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
  border-radius: 50%;
}

.day-active {
  background-color: var(--primary-color);
  color: white;
}

.day-has-event {
  position: relative;
}

.day-has-event::after {
  content: '';
  position: absolute;
  bottom: 2px;
  left: 50%;
  transform: translateX(-50%);
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background-color: var(--primary-color);
}

/* 图表容器高度调整 */
.chart-container {
  height: 130px; /* 从140px减小到130px */
  position: relative;
  margin-top: 5px;
}

/* 图表柱样式 */
.chart-bar {
  position: absolute;
  bottom: 0;
  width: 18px; /* 从20px减小到18px */
  background-color: rgba(88, 76, 228, 0.2);
  border-radius: 4px 4px 0 0;
  transition: height 0.8s ease;
}

.chart-value {
  position: absolute;
  bottom: -20px; /* 从-25px减小到-20px */
  width: 18px; /* 从20px减小到18px */
  text-align: center;
  font-size: 10px; /* 从11px减小到10px */
  color: var(--text-secondary);
}

/* 贡献图样式 */
.contribution-grid {
  display: flex;
  flex-direction: column;
  position: relative;
  height: 95px; /* 从110px减小到95px，整体缩小 */
  margin-bottom: 0; /* 移除底部间距 */
  margin-top: 0; /* 移除顶部间距 */
}

.month-labels {
  display: flex;
  justify-content: space-between;
  font-size: 10px; /* 保持字体大小不变 */
  color: var(--text-secondary);
  padding: 0 5px 2px 30px; /* 减少底部内边距 */
}

.month-labels div:last-child {
  padding-right: 10px; /* 保持最右侧标签的右边距 */
}

.week-labels {
  position: absolute;
  left: 5px;
  top: 22px; /* 从25px减少到22px，与格子对齐 */
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: calc(100% - 22px); /* 调整高度适应新位置 */
  font-size: 10px; /* 从12px减少到10px */
  color: var(--text-secondary);
  transition: opacity 0.3s ease;
  opacity: 0;
}

.contribution-cells {
  margin-left: 25px;
  display: grid;
  grid-template-rows: repeat(7, 1fr);
  grid-template-columns: repeat(18, 1fr); /* 保持列数不变 */
  grid-gap: 1.5px; /* 从2px减少到1.5px，使格子更紧凑 */
  height: calc(100% - 18px); /* 保持高度值不变 */
}

.contribution-cell {
  border-radius: 1.5px; /* 从2px减小到1.5px */
  background-color: rgba(88, 76, 228, 0.1);
  transition: transform 0.2s ease, background-color 0.2s ease;
  aspect-ratio: 1/1; /* 保持格子为正方形 */
}

.contribution-cell:hover {
  transform: scale(1.15);
}

.contribution-stats {
  display: flex;
  justify-content: space-between;
  margin-top: 0; /* 移除上边距 */
  border-top: none; /* 移除边框 */
  padding-top: 0; /* 移除内边距 */
  padding-left: 15px; /* 保持左右内边距不变 */
  padding-right: 15px;
}

.contribution-stat {
  text-align: center;
}

.stat-value {
  font-size: 16px; /* 保持文字大小不变 */
  font-weight: 600;
  color: var(--primary-color);
}

.stat-label {
  font-size: 11px; /* 保持标签文字大小不变 */
  color: var(--text-secondary);
  margin-top: 2px;
}

/* 新版近期效率一览卡片样式 */
.efficiency-overview {
  display: flex;
  flex-direction: column;
  height: 100%;
  padding: 3px 0 0; /* 修改padding，移除底部内边距 */
}

#efficiencyGridContainer {
  flex: 1;
  position: relative;
  display: flex;
  flex-direction: column;
  margin-bottom: 5px; /* 从15px减少到5px，缩小与统计数据的间距 */
  margin-top: -5px; /* 添加负边距，进一步上移整个网格 */
}

.efficiency-grid {
  display: grid;
  grid-template-columns: repeat(18, 1fr);
  grid-template-rows: repeat(7, 1fr);
  gap: 3px; /* 从2px增加到3px，进一步增大格子间距 */
  height: calc(100% - 20px);
  margin-top: 16px;
  position: relative;
  transform: scale(0.95); /* 从0.9放大到0.95 */
  transform-origin: center top;
  margin-left: auto;
  margin-right: auto;
  width: calc(100% - 40px);
}

.efficiency-month-labels {
  position: absolute;
  top: 0;
  left: 45px; /* 从35px增加到45px，整体右移月份标签 */
  right: 5px;
  height: 16px; /* 固定高度 */
  font-size: 10px;
  color: var(--text-secondary);
}

.efficiency-month-labels span {
  /* 已在JS中使用绝对定位 */
  transform: translateX(-50%); /* 确保标签中心对准格子列 */
}

.efficiency-day-labels {
  position: absolute;
  left: 5px;
  top: 16px; /* 从月份标签下方开始 */
  height: calc(100% - 16px);
  width: 15px; /* 固定宽度 */
  font-size: 10px; /* 从12px减少到10px */
  color: var(--text-secondary);
  opacity: 0; /* 默认隐藏 */
  transition: opacity 0.3s ease;
}

.efficiency-day-labels span {
  /* 已在JS中使用绝对定位 */
  transform: translateY(-50%); /* 确保标签中心对准格子行 */
}

.efficiency-cell {
  border-radius: 1.5px; /* 从2px减小到1.5px */
  transition: transform 0.2s ease;
  aspect-ratio: 1/1;
}

.efficiency-cell:hover {
  transform: scale(1.15);
}

.efficiency-stats {
  display: flex;
  justify-content: space-around;
  margin-top: auto;
  padding: 0 20px;
  opacity: 0; /* 默认隐藏统计数据 */
  transition: opacity 0.3s ease; /* 添加过渡效果 */
  margin-bottom: 10px; /* 添加底部边距，为上移腾出空间 */
}

/* 在侧边栏展开时显示星期标签和统计数据 */
.sidebar:hover ~ .main-container .efficiency-day-labels,
.sidebar:hover ~ .main-container .efficiency-stats {
  opacity: 1;
}

.efficiency-stat {
  text-align: center;
}

.efficiency-value {
  font-size: 16px; /* 从20px减小到16px */
  font-weight: 600;
  color: var(--primary-color);
}

.efficiency-label {
  font-size: 10px; /* 从12px减小到10px */
  color: var(--text-secondary);
  margin-top: 2px; /* 从3px减小到2px，使标签与数值更紧凑 */
}

/* 动画延迟 */
.dashboard-grid .card:nth-child(1) { animation-delay: 0.1s; }
.dashboard-grid .card:nth-child(2) { animation-delay: 0.2s; }
.dashboard-grid .card:nth-child(3) { animation-delay: 0.3s; }
.dashboard-grid .card:nth-child(4) { animation-delay: 0.4s; }
.dashboard-grid .card:nth-child(5) { animation-delay: 0.5s; }
.dashboard-grid .card:nth-child(6) { animation-delay: 0.6s; }

/* 拖拽相关样式 */
.sortable-ghost {
  opacity: 0.4;
  transform: scale(0.95);
  box-shadow: 0 0 30px rgba(88, 76, 228, 0.25);
  z-index: 10; /* 提高拖拽中ghost元素的层级 */
}

.sortable-chosen {
  z-index: 10;
  box-shadow: 0 15px 30px rgba(88, 76, 228, 0.2);
}

.sortable-drag {
  opacity: 0.9;
  transform: scale(1.05) rotate(1deg);
  box-shadow: 0 20px 40px rgba(88, 76, 228, 0.3);
  z-index: 11; /* 确保拖拽中的元素位于最上层 */
}

/* 卡片标题悬停效果 */
.card-title {
  cursor: grab;
  padding: 5px;
  margin: -5px;
  margin-bottom: 15px;
  border-radius: 8px;
}

.card-title:hover {
  background-color: rgba(88, 76, 228, 0.08); /* 增强悬浮时的视觉效果 */
}

.card-title:active {
  cursor: grabbing;
}

/* 重置布局按钮样式 */
#resetLayout, .reset-layout-btn {
  cursor: pointer;
  transition: transform 0.2s ease, background-color 0.2s ease;
  padding: 5px 10px;
  border-radius: 4px;
}

#resetLayout:hover, .reset-layout-btn:hover {
  transform: scale(1.05);
  background-color: rgba(88, 76, 228, 0.08);
}

#resetLayout:active, .reset-layout-btn:active {
  transform: scale(0.95);
  background-color: rgba(88, 76, 228, 0.12);
}

/* 定制滚动条 */
::-webkit-scrollbar {
  width: 8px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.1);
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.2);
}

/* 动效样式 */
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes pulse {
  0% { opacity: 0.6; }
  50% { opacity: 1; }
  100% { opacity: 0.6; }
}

/* 恢复默认状态下的呼吸效果 */
.hitokoto-content {
  animation: pulse 2.5s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

.hitokoto-content span {
  animation: pulse 2.5s cubic-bezier(0.4, 0, 0.6, 1) infinite;
  animation-delay: 0.8s;
}

/* 添加一言作者样式 */
.hitokoto-author {
  color: #777;
  margin-left: 10px;
  transition: color 0.3s ease;
}

/* 当悬停在一言容器上时，作者名称也变色 */
.welcome-subtitle:hover .hitokoto-author {
  color: var(--primary-color);
}

/* 响应式调整 */
@media (max-width: 1300px) {
  :root {
    --app-width: 1024px;
    --app-height: 720px;
  }
  
  .dashboard-grid {
    grid-template-columns: repeat(6, 1fr);
  }
  
  .card-large {
    grid-column: span 4; /* 保持大卡片占4列 */
  }
}

@media (max-width: 1080px) {
  :root {
    --app-width: 90vw;
    --app-height: 80vh;
  }
  
  .sidebar {
    width: 60px;
  }
  
  .dashboard-grid {
    grid-template-columns: repeat(6, 1fr);
  }
  
  .card-large {
    grid-column: span 4; /* 保持大卡片占4列 */
  }
}

/* Material Icons样式 */
.material-icons-round {
  font-family: 'Material Icons Round';
  font-weight: normal;
  font-style: normal;
  font-size: 24px;
  line-height: 1;
  letter-spacing: normal;
  text-transform: none;
  display: inline-block;
  white-space: nowrap;
  word-wrap: normal;
  direction: ltr;
  -webkit-font-feature-settings: 'liga';
  -webkit-font-smoothing: antialiased;
}

router-link {
  text-decoration: none;
  color: inherit;
}

/* 新的本周效率分析卡片样式 */
.weekly-efficiency {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 15px;
}

.efficiency-donut-container {
  flex: 0 0 auto;
  width: 110px;
  height: 110px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.efficiency-donut {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: conic-gradient(
    var(--primary-color) 0% 78%, 
    rgba(88, 76, 228, 0.2) 78% 100%
  );
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.efficiency-center {
  width: 70px;
  height: 70px;
  border-radius: 50%;
  background-color: white;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.efficiency-percentage {
  font-size: 20px;
  font-weight: 600;
  color: var(--primary-color);
}

.efficiency-label {
  font-size: 10px;
  color: var(--text-secondary);
}

.efficiency-details {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.efficiency-detail-item {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 18px;
}

.detail-day {
  flex: 0 0 32px;
  font-size: 11px;
  color: var(--text-secondary);
  text-align: right;
}

.detail-bar-container {
  flex: 1;
  height: 8px;
  background-color: rgba(88, 76, 228, 0.1);
  border-radius: 4px;
  overflow: hidden;
}

.detail-bar {
  height: 100%;
  background-color: var(--primary-color);
  border-radius: 4px;
}

.detail-percentage {
  flex: 0 0 30px;
  font-size: 11px;
  color: var(--text-secondary);
}

.efficiency-stats-row {
  display: flex;
  justify-content: space-evenly;
  padding-top: 2px;
  margin-bottom: 8px;
}

.efficiency-stat-item {
  text-align: center;
}

.stat-value {
  font-size: 12px;
  font-weight: 600;
  color: var(--primary-color);
}

.stat-label {
  font-size: 8px;
  color: var(--text-secondary);
  margin-top: 0px;
}

/* 昼夜模式切换按钮样式 */
.theme-switch {
  --toggle-size: 15px; /* 调整大小，原始是30px */
  --container-width: 5.625em;
  --container-height: 2.5em;
  --container-radius: 6.25em;
  --container-light-bg: #3D7EAE;
  --container-night-bg: #1D1F2C;
  --circle-container-diameter: 3.375em;
  --sun-moon-diameter: 2.125em;
  --sun-bg: #ECCA2F;
  --moon-bg: #C4C9D1;
  --spot-color: #959DB1;
  --circle-container-offset: calc((var(--circle-container-diameter) - var(--container-height)) / 2 * -1);
  --stars-color: #fff;
  --clouds-color: #F3FDFF;
  --back-clouds-color: #AACADF;
  --transition: .5s cubic-bezier(0, -0.02, 0.4, 1.25);
  --circle-transition: .3s cubic-bezier(0, -0.02, 0.35, 1.17);
}

.theme-switch, .theme-switch *, .theme-switch *::before, .theme-switch *::after {
  -webkit-box-sizing: border-box;
  box-sizing: border-box;
  margin: 0;
  padding: 0;
  font-size: var(--toggle-size);
}

.theme-switch__container {
  width: var(--container-width);
  height: var(--container-height);
  background-color: var(--container-light-bg);
  border-radius: var(--container-radius);
  overflow: hidden;
  cursor: pointer;
  -webkit-box-shadow: 0em -0.062em 0.062em rgba(0, 0, 0, 0.25), 0em 0.062em 0.125em rgba(255, 255, 255, 0.94);
  box-shadow: 0em -0.062em 0.062em rgba(0, 0, 0, 0.25), 0em 0.062em 0.125em rgba(255, 255, 255, 0.94);
  -webkit-transition: var(--transition);
  -o-transition: var(--transition);
  transition: var(--transition);
  position: relative;
}

.theme-switch__container::before {
  content: "";
  position: absolute;
  z-index: 1;
  inset: 0;
  -webkit-box-shadow: 0em 0.05em 0.187em rgba(0, 0, 0, 0.25) inset, 0em 0.05em 0.187em rgba(0, 0, 0, 0.25) inset;
  box-shadow: 0em 0.05em 0.187em rgba(0, 0, 0, 0.25) inset, 0em 0.05em 0.187em rgba(0, 0, 0, 0.25) inset;
  border-radius: var(--container-radius)
}

.theme-switch__checkbox {
  display: none;
}

.theme-switch__circle-container {
  width: var(--circle-container-diameter);
  height: var(--circle-container-diameter);
  background-color: rgba(255, 255, 255, 0.1);
  position: absolute;
  left: var(--circle-container-offset);
  top: var(--circle-container-offset);
  border-radius: var(--container-radius);
  -webkit-box-shadow: inset 0 0 0 3.375em rgba(255, 255, 255, 0.1), inset 0 0 0 3.375em rgba(255, 255, 255, 0.1), 0 0 0 0.625em rgba(255, 255, 255, 0.1), 0 0 0 1.25em rgba(255, 255, 255, 0.1);
  box-shadow: inset 0 0 0 3.375em rgba(255, 255, 255, 0.1), inset 0 0 0 3.375em rgba(255, 255, 255, 0.1), 0 0 0 0.625em rgba(255, 255, 255, 0.1), 0 0 0 1.25em rgba(255, 255, 255, 0.1);
  display: -webkit-box;
  display: -ms-flexbox;
  display: flex;
  -webkit-transition: var(--circle-transition);
  -o-transition: var(--circle-transition);
  transition: var(--circle-transition);
  pointer-events: none;
}

.theme-switch__sun-moon-container {
  pointer-events: auto;
  position: relative;
  z-index: 2;
  width: var(--sun-moon-diameter);
  height: var(--sun-moon-diameter);
  margin: auto;
  border-radius: var(--container-radius);
  background-color: var(--sun-bg);
  -webkit-box-shadow: 0.062em 0.062em 0.062em 0em rgba(254, 255, 239, 0.61) inset, 0em -0.062em 0.062em 0em #a1872a inset;
  box-shadow: 0.062em 0.062em 0.062em 0em rgba(254, 255, 239, 0.61) inset, 0em -0.062em 0.062em 0em #a1872a inset;
  -webkit-filter: drop-shadow(0.062em 0.125em 0.125em rgba(0, 0, 0, 0.25)) drop-shadow(0em 0.062em 0.125em rgba(0, 0, 0, 0.25));
  filter: drop-shadow(0.062em 0.125em 0.125em rgba(0, 0, 0, 0.25)) drop-shadow(0em 0.062em 0.125em rgba(0, 0, 0, 0.25));
  overflow: hidden;
  -webkit-transition: var(--transition);
  -o-transition: var(--transition);
  transition: var(--transition);
}

.theme-switch__moon {
  -webkit-transform: translateX(100%);
  -ms-transform: translateX(100%);
  transform: translateX(100%);
  width: 100%;
  height: 100%;
  background-color: var(--moon-bg);
  border-radius: inherit;
  -webkit-box-shadow: 0.062em 0.062em 0.062em 0em rgba(254, 255, 239, 0.61) inset, 0em -0.062em 0.062em 0em #969696 inset;
  box-shadow: 0.062em 0.062em 0.062em 0em rgba(254, 255, 239, 0.61) inset, 0em -0.062em 0.062em 0em #969696 inset;
  -webkit-transition: var(--transition);
  -o-transition: var(--transition);
  transition: var(--transition);
  position: relative;
}

.theme-switch__spot {
  position: absolute;
  top: 0.75em;
  left: 0.312em;
  width: 0.75em;
  height: 0.75em;
  border-radius: var(--container-radius);
  background-color: var(--spot-color);
  -webkit-box-shadow: 0em 0.0312em 0.062em rgba(0, 0, 0, 0.25) inset;
  box-shadow: 0em 0.0312em 0.062em rgba(0, 0, 0, 0.25) inset;
}

.theme-switch__spot:nth-of-type(2) {
  width: 0.375em;
  height: 0.375em;
  top: 0.937em;
  left: 1.375em;
}

.theme-switch__spot:nth-last-of-type(3) {
  width: 0.25em;
  height: 0.25em;
  top: 0.312em;
  left: 0.812em;
}

.theme-switch__clouds {
  width: 1.25em;
  height: 1.25em;
  background-color: var(--clouds-color);
  border-radius: var(--container-radius);
  position: absolute;
  bottom: -0.625em;
  left: 0.312em;
  -webkit-box-shadow: 0.937em 0.312em var(--clouds-color), -0.312em -0.312em var(--back-clouds-color), 1.437em 0.375em var(--clouds-color), 0.5em -0.125em var(--back-clouds-color), 2.187em 0 var(--clouds-color), 1.25em -0.062em var(--back-clouds-color), 2.937em 0.312em var(--clouds-color), 2em -0.312em var(--back-clouds-color), 3.625em -0.062em var(--clouds-color), 2.625em 0em var(--back-clouds-color), 4.5em -0.312em var(--clouds-color), 3.375em -0.437em var(--back-clouds-color), 4.625em -1.75em 0 0.437em var(--clouds-color), 4em -0.625em var(--back-clouds-color), 4.125em -2.125em 0 0.437em var(--back-clouds-color);
  box-shadow: 0.937em 0.312em var(--clouds-color), -0.312em -0.312em var(--back-clouds-color), 1.437em 0.375em var(--clouds-color), 0.5em -0.125em var(--back-clouds-color), 2.187em 0 var(--clouds-color), 1.25em -0.062em var(--back-clouds-color), 2.937em 0.312em var(--clouds-color), 2em -0.312em var(--back-clouds-color), 3.625em -0.062em var(--clouds-color), 2.625em 0em var(--back-clouds-color), 4.5em -0.312em var(--clouds-color), 3.375em -0.437em var(--back-clouds-color), 4.625em -1.75em 0 0.437em var(--clouds-color), 4em -0.625em var(--back-clouds-color), 4.125em -2.125em 0 0.437em var(--back-clouds-color);
  -webkit-transition: 0.5s cubic-bezier(0, -0.02, 0.4, 1.25);
  -o-transition: 0.5s cubic-bezier(0, -0.02, 0.4, 1.25);
  transition: 0.5s cubic-bezier(0, -0.02, 0.4, 1.25);
}

.theme-switch__stars-container {
  position: absolute;
  color: var(--stars-color);
  top: -100%;
  left: 0.312em;
  width: 2.75em;
  height: auto;
  -webkit-transition: var(--transition);
  -o-transition: var(--transition);
  transition: var(--transition);
}

/* 切换动作 */
.theme-switch__checkbox:checked + .theme-switch__container {
  background-color: var(--container-night-bg);
}

.theme-switch__checkbox:checked + .theme-switch__container .theme-switch__circle-container {
  left: calc(100% - var(--circle-container-offset) - var(--circle-container-diameter));
}

.theme-switch__checkbox:checked + .theme-switch__container .theme-switch__circle-container:hover {
  left: calc(100% - var(--circle-container-offset) - var(--circle-container-diameter) - 0.187em)
}

.theme-switch__circle-container:hover {
  left: calc(var(--circle-container-offset) + 0.187em);
}

.theme-switch__checkbox:checked + .theme-switch__container .theme-switch__moon {
  -webkit-transform: translate(0);
  -ms-transform: translate(0);
  transform: translate(0);
}

.theme-switch__checkbox:checked + .theme-switch__container .theme-switch__clouds {
  bottom: -4.062em;
}

.theme-switch__checkbox:checked + .theme-switch__container .theme-switch__stars-container {
  top: 50%;
  -webkit-transform: translateY(-50%);
  -ms-transform: translateY(-50%);
  transform: translateY(-50%);
}

.add-task-btn-small {
  margin-left: auto;
  padding: 5px 12px;
  border-radius: 6px;
  font-size: 12px;
  cursor: pointer;
  background-color: rgba(88, 76, 228, 0.1);
  color: var(--primary-color);
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 4px;
}

.add-task-btn-small:hover {
  background-color: rgba(88, 76, 228, 0.2);
  transform: translateY(-2px);
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px 0;
  color: var(--text-tertiary);
  text-align: center;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 10px;
  opacity: 0.5;
}

.empty-icon i {
  font-size: 48px;
}

.empty-text {
  font-size: 14px;
  opacity: 0.7;
}

/* 以下是旧的空状态样式，保留但不再使用 */
.empty-task-list {
  text-align: center;
  padding: 30px 20px;
  color: var(--text-secondary);
  font-size: 14px;
  background-color: rgba(0, 0, 0, 0.02);
  border-radius: 8px;
  margin: 15px 0;
  min-height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-direction: column;
}

.empty-task-list p {
  margin: 0;
  padding: 0;
  line-height: 1.5;
  max-width: 80%;
}

.dark-mode .empty-task-list {
  background-color: rgba(255, 255, 255, 0.05);
}

/* 添加一个图标到空任务列表提示 */
.empty-task-list::before {
  content: '';
  display: block;
  width: 40px;
  height: 40px;
  background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="%23999"><path d="M19 3h-4.2c-0.4-1.2-1.5-2-2.8-2s-2.4 0.8-2.8 2H5c-1.1 0-2 0.9-2 2v14c0 1.1 0.9 2 2 2h14c1.1 0 2-0.9 2-2V5c0-1.1-0.9-2-2-2zm-7 0c0.6 0 1 0.4 1 1s-0.4 1-1 1-1-0.4-1-1 0.4-1 1-1z"/></svg>');
  background-repeat: no-repeat;
  background-position: center;
  background-size: contain;
  margin-bottom: 15px;
  opacity: 0.5;
}

.task-item {
  display: flex;
  align-items: center;
  padding: 12px 15px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  transition: background-color 0.2s ease;
  cursor: default;
}

.task-modal-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999; /* 提高z-index值 */
  isolation: isolate; /* 创建新的层叠上下文 */
}

.task-modal {
  background-color: white;
  border-radius: 10px;
  width: 700px; /* 增加宽度以适应水平布局 */
  max-width: 90%;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  animation: modal-in 0.3s ease;
  position: relative; /* 确保模态框内容创建新的层叠上下文 */
  z-index: 10000; /* 确保模态框内容在背景之上 */
}

/* 确保表单元素可点击 */
.task-modal input,
.task-modal select,
.task-modal button,
.task-modal .priority-option {
  position: relative;
  z-index: 10001; /* 高于模态框本身 */
  cursor: pointer;
  pointer-events: auto !important; /* 确保元素始终可交互 */
}

/* 确保表单元素在鼠标悬停时有明显反馈 */
.task-modal input:hover,
.task-modal select:hover {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 1px rgba(88, 76, 228, 0.2);
}

/* 添加标题输入框自动聚焦样式 */
.task-modal input:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px rgba(88, 76, 228, 0.3);
}

.dark-mode .task-modal {
  background-color: #2a2a2a;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.3);
}

@keyframes modal-in {
  from { transform: translateY(20px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.task-modal-header {
  padding: 15px 20px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dark-mode .task-modal-header {
  border-bottom-color: rgba(255, 255, 255, 0.08);
}

.task-modal-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.task-modal-body {
  padding: 20px;
}

.task-modal-footer {
  padding: 15px 20px;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.dark-mode .task-modal-footer {
  border-top-color: rgba(255, 255, 255, 0.08);
}

.form-group {
  margin-bottom: 15px;
}

.form-row {
  display: flex;
  gap: 15px;
  margin-bottom: 15px;
}

.half-width {
  flex: 1;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-size: 14px;
  color: var(--text-secondary);
}

.form-group input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 5px;
  font-size: 14px;
  background-color: white;
  color: var(--text-color);
}

.dark-mode .form-group input {
  background-color: rgba(40, 40, 40, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e0e0e0;
}

.priority-selector {
  display: flex;
  gap: 10px;
}

.priority-option {
  flex: 1;
  height: 38px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 5px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
  /* 移除边框，原先是通过背景色和边框创建的外观 */
  border: none;
  /* 增加阴影来分隔不同的选项，替代边框效果 */
  box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.05);
}

.dark-mode .priority-option {
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.05);
}

.priority-option.low {
  background-color: rgba(76, 175, 80, 0.1);
  color: #4caf50;
}

.priority-option.medium {
  background-color: rgba(244, 167, 50, 0.1);
  color: #f4a732;
}

.priority-option.high {
  background-color: rgba(243, 66, 66, 0.1);
  color: #f34242;
}

.priority-option.active {
  transform: scale(1.05);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border: none; /* 确保激活状态也没有边框 */
}

.priority-option.low.active {
  background-color: rgba(76, 175, 80, 0.3);
}

.priority-option.medium.active {
  background-color: rgba(244, 167, 50, 0.3);
}

.priority-option.high.active {
  background-color: rgba(243, 66, 66, 0.3);
}

.cancel-btn {
  padding: 8px 16px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 5px;
  background-color: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
}

.cancel-btn:hover {
  background-color: rgba(0, 0, 0, 0.05);
}

.save-btn {
  padding: 8px 16px;
  border: none;
  border-radius: 5px;
  background-color: var(--primary-color);
  color: white;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
}

.save-btn:hover {
  background-color: var(--primary-light);
}

.save-btn:disabled {
  background-color: rgba(88, 76, 228, 0.5);
  cursor: not-allowed;
}

.dark-mode .filter-btn {
  background-color: rgba(88, 76, 228, 0.08);
}

.dark-mode .filter-btn:hover {
  background-color: rgba(88, 76, 228, 0.15);
}

.dark-mode .filter-btn.active {
  background-color: rgba(88, 76, 228, 0.25);
  box-shadow: 0 2px 6px rgba(88, 76, 228, 0.25);
}

.input-focus-line {
  height: 2px;
  background-color: var(--primary-color);
  margin-top: 5px;
}

.close-icon {
  cursor: pointer;
  font-size: 18px;
  color: var(--text-secondary);
}

.btn-text {
  margin-right: 5px;
}

.btn-icon {
  display: inline-flex;
  align-items: center;
}

/* 模态窗口淡入淡出动画 */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

/* 模态窗口缩放动画 */
.modal-scale-enter-active,
.modal-scale-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.modal-scale-enter-from,
.modal-scale-leave-to {
  opacity: 0;
  transform: scale(0.9);
}

/* 输入框焦点线动画 */
.input-line-enter-active,
.input-line-leave-active {
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
}

.input-line-enter-from,
.input-line-leave-to {
  transform: scaleX(0);
  opacity: 0;
}

.input-line-enter-to,
.input-line-leave-from {
  transform: scaleX(1);
  opacity: 1;
}

/* 输入焦点线 */
.input-focus-line {
  height: 2px;
  background-color: var(--primary-color);
  transform-origin: center;
  transition: transform 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  transform: scaleX(1);
  margin-top: -1px;
}

/* 关闭图标样式 */
.close-icon {
  cursor: pointer;
  font-size: 20px;
  color: var(--text-secondary);
  transition: all 0.2s ease;
}

.close-icon:hover {
  color: var(--primary-color);
  transform: rotate(90deg);
}

/* 保存按钮样式优化 */
.save-btn {
  padding: 8px 16px;
  border: none;
  border-radius: 5px;
  background-color: var(--primary-color);
  color: white;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.save-btn:hover {
  background-color: var(--primary-light);
  transform: translateY(-1px);
  box-shadow: 0 2px 6px rgba(88, 76, 228, 0.3);
}

.save-btn:active {
  transform: translateY(0);
  box-shadow: 0 1px 3px rgba(88, 76, 228, 0.2);
}

.save-btn:disabled {
  background-color: rgba(88, 76, 228, 0.5);
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.btn-text {
  margin-right: 5px;
}

.btn-icon {
  display: inline-flex;
  align-items: center;
  font-size: 16px;
}

.btn-icon i {
  font-size: 16px;
}

/* 取消按钮样式优化 */
.cancel-btn {
  padding: 8px 16px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 5px;
  background-color: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
}

.cancel-btn:hover {
  background-color: rgba(0, 0, 0, 0.05);
  color: var(--text-color);
}

.cancel-btn:active {
  background-color: rgba(0, 0, 0, 0.08);
}

/* 暗黑模式适配 */
.dark-mode .task-modal {
  background-color: #2a2a2a;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.3);
}

.dark-mode .task-modal-header,
.dark-mode .task-modal-footer {
  border-color: rgba(255, 255, 255, 0.08);
}

.dark-mode .task-modal-header h3 {
  color: #ffffff;
}

.dark-mode .form-group label {
  color: #e0e0e0;
}

.dark-mode .form-group input {
  background-color: rgba(40, 40, 40, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e0e0e0;
}

.dark-mode .form-group input:focus {
  outline: none;
  border-color: var(--primary-color);
}

.dark-mode .cancel-btn {
  border-color: rgba(255, 255, 255, 0.1);
  color: rgba(255, 255, 255, 0.6);
}

.dark-mode .cancel-btn:hover {
  background-color: rgba(255, 255, 255, 0.08);
  color: rgba(255, 255, 255, 0.9);
}

.dark-mode .cancel-btn:active {
  background-color: rgba(255, 255, 255, 0.12);
}

.task-modal input:focus {
  outline: none;
  border-color: var(--primary-color);
}

.task-modal input[type="time"],
.task-modal input[type="date"] {
  cursor: pointer;
  position: relative;
  transition: all 0.2s ease;
}

.task-modal input[type="time"]:hover,
.task-modal input[type="date"]:hover {
  border-color: var(--primary-color);
  background-color: rgba(88, 76, 228, 0.03);
}

/* 暗黑模式下的样式 */
.dark-mode .task-modal input[type="time"]:hover,
.dark-mode .task-modal input[type="date"]:hover {
  border-color: var(--primary-color);
  background-color: rgba(88, 76, 228, 0.1);
}

/* 添加确认模态窗口样式 */
.confirm-modal-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  animation: fade-in 0.2s ease-out;
}

.confirm-modal {
  background-color: white;
  border-radius: 10px;
  width: 700px; /* 与任务模态框宽度保持一致 */
  max-width: 90%;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  animation: modal-in 0.3s ease;
}

.confirm-modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
}

.confirm-modal-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--text-color);
}

.confirm-modal-body {
  padding: 20px;
  overflow-y: auto;
}

.confirm-modal-body p {
  margin-top: 0;
  font-size: 16px;
  margin-bottom: 16px;
}

.task-summary {
  background-color: rgba(88, 76, 228, 0.05);
  border-radius: 8px;
  padding: 15px;
  margin-top: 15px;
  display: flex;
  gap: 20px;
}

.summary-column {
  flex: 1;
}

.summary-item {
  margin-bottom: 8px;
  display: flex;
}

.summary-item:last-child {
  margin-bottom: 0;
}

.summary-label {
  font-weight: 500;
  min-width: 80px;
  color: var(--text-secondary);
}

.summary-value {
  color: var(--text-color);
  font-weight: 500;
}

.confirm-modal-footer {
  display: flex;
  justify-content: flex-end;
  padding: 16px 20px;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

/* 添加过期任务样式 */
.task-expired {
  background-color: rgba(243, 66, 66, 0.05);
  border-left: 3px solid #f34242;
}

.task-date-expired {
  color: #f34242;
}

.dark-mode .task-expired {
  background-color: rgba(243, 66, 66, 0.1);
}

.tag-selector {
  display: flex;
  flex-direction: column;
  gap: 8px;
  width: 100%;
}

.tag-select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 5px;
  font-size: 14px;
  background-color: white;
  color: var(--text-color);
  cursor: pointer;
  transition: all 0.2s ease;
}

.dark-mode .tag-select {
  background-color: rgba(40, 40, 40, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e0e0e0;
}

.tag-select:hover {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 1px rgba(88, 76, 228, 0.1);
}

.tag-select:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 2px rgba(88, 76, 228, 0.2);
}

.custom-tag-input {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 5px;
  padding: 5px 0;
}

.custom-tag-input input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 5px;
  font-size: 14px;
  background-color: white;
  color: var(--text-color);
}

.dark-mode .custom-tag-input input {
  background-color: rgba(40, 40, 40, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e0e0e0;
}

.custom-tag-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  border: none;
  border-radius: 50%;
  background-color: rgba(88, 76, 228, 0.1);
  color: var(--primary-color);
  cursor: pointer;
  transition: all 0.2s ease;
}

.custom-tag-btn:hover {
  background-color: rgba(88, 76, 228, 0.2);
  transform: translateY(-1px);
}

.custom-tag-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.add-custom-tag-btn {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 6px 10px;
  border-radius: 20px;
  background-color: rgba(88, 76, 228, 0.08);
  color: var(--primary-color);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
  width: fit-content;
  pointer-events: auto; /* 确保鼠标事件不会透传 */
}

.add-custom-tag-btn:hover {
  background-color: rgba(88, 76, 228, 0.15);
  transform: translateY(-1px);
}

.add-custom-tag-btn i {
  font-size: 16px;
}

/* 删除之前错误添加的类 */
.isAddingCustomTag,
.cancelAddCustomTag {
  display: none;
}

/* 任务标签样式 */
.task-tag {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: #584CE4; /* 使用主题色显示标签 */
  background-color: rgba(88, 76, 228, 0.08);
  border-radius: 12px;
  padding: 2px 8px;
}

.dark-mode .task-tag {
  background-color: rgba(88, 76, 228, 0.15);
}

.task-tag i {
  margin-right: 4px;
  font-size: 10px !important;
}

/* 任务模态框内容布局 */
.task-form-container {
  display: flex;
  gap: 20px;
  align-items: flex-start; /* 确保顶部对齐 */
}

.task-form-left,
.task-form-right {
  flex: 1;
  min-width: 0; /* 确保子元素不会溢出 */
  display: flex;
  flex-direction: column;
}

/* 确保表单组行高一致 */
.form-group {
  margin-bottom: 15px;
  display: flex;
  flex-direction: column;
}

/* 特别优化日期和优先级的对齐 */
.duedate-group {
  margin-top: -12px; /* 将margin修改为-12px，使其向上移动，减少与上方时间输入框的间距 */
  height: auto;
  display: flex;
  flex-direction: column;
}

.priority-group {  /* 分离定义，使优先级选择器不受影响 */
  margin-top: 0;
  height: auto;
  display: flex;
  flex-direction: column;
}

/* 确保输入框和选择器高度一致 */
.form-group input[type="date"],
.priority-selector {
  height: 38px; /* 统一高度 */
}

.priority-selector {
  display: flex;
  gap: 10px;
  align-items: center; /* 垂直居中 */
}

.priority-option {
  flex: 1;
  height: 38px; /* 与日期输入框保持一致 */
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 5px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
}

@media (max-width: 650px) {
  .task-form-container {
    flex-direction: column;
  }
  
  .task-modal {
    width: 90%;
  }
  
  .task-summary {
    flex-direction: column;
    gap: 10px;
  }
  
  .confirm-modal {
    width: 90%;
  }
}

/* 修改头部样式，增加一些padding */
.task-modal-header, 
.confirm-modal-header {
  padding: 18px 24px;
}

.task-modal-body, 
.confirm-modal-body {
  padding: 24px;
}

.task-modal-footer, 
.confirm-modal-footer {
  padding: 18px 24px;
}

/* 自定义标签选择器样式 */
.tag-selector {
  width: 100%;
  position: relative;
}

.custom-select {
  width: 100%;
  position: relative;
}

.select-trigger {
  width: 100%;
  padding: 0 12px; /* 修改垂直内边距为0，水平保持不变 */
  height: 38px; /* 与时间输入框保持一致的高度 */
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 6px;
  background-color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 14px;
  color: var(--text-color);
}

.select-trigger .placeholder {
  color: var(--text-secondary);
}

.select-trigger:hover {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 1px rgba(88, 76, 228, 0.1);
}

.dark-mode .select-trigger {
  background-color: rgba(40, 40, 40, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e0e0e0;
}

.select-dropdown {
  position: absolute;
  top: calc(100% + 5px);
  left: 0;
  width: 100%;
  background-color: white;
  border-radius: 6px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  z-index: 11000; /* 提高z-index确保在其他元素之上 */
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid rgba(0, 0, 0, 0.1);
  pointer-events: auto; /* 确保鼠标事件不会透传 */
}

.dark-mode .select-dropdown {
  background-color: #2a2a2a;
  border-color: rgba(255, 255, 255, 0.1);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}

.dropdown-section {
  padding: 10px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
  background-color: inherit; /* 继承父元素背景色 */
}

.dark-mode .dropdown-section {
  border-bottom-color: rgba(255, 255, 255, 0.05);
}

.dropdown-section:last-child {
  border-bottom: none;
}

.dropdown-section-title {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  padding-left: 5px;
}

.tag-options {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  pointer-events: auto; /* 确保鼠标事件不会透传 */
}

.tag-option {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 6px 10px;
  border-radius: 20px;
  background-color: rgba(88, 76, 228, 0.08);
  color: var(--primary-color);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
  overflow: hidden;
  max-width: 120px;
  pointer-events: auto; /* 确保鼠标事件不会透传 */
}

.tag-option.tag-expanded {
  max-width: 150px;
  padding-right: 30px;
}

.tag-option:hover {
  background-color: rgba(88, 76, 228, 0.15);
  transform: translateY(-1px);
}

.tag-option.selected {
  background-color: var(--primary-color);
  color: white;
}

.tag-option i {
  font-size: 14px;
  min-width: 14px;
}

.tag-option span {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.tag-delete-btn {
  position: absolute;
  right: 5px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background-color: rgba(243, 66, 66, 0.15);
  color: #f34242;
  opacity: 0;
  transform: translateX(20px);
  transition: all 0.3s ease;
}

.tag-option:hover .tag-delete-btn {
  opacity: 1;
  transform: translateX(0);
}

.tag-delete-btn:hover {
  background-color: rgba(243, 66, 66, 0.25);
  transform: scale(1.1);
}

.tag-option.selected .tag-delete-btn {
  color: white;
  background-color: rgba(255, 255, 255, 0.2);
}

.tag-delete-btn i {
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  margin: 0;
  padding: 0;
  line-height: 1;
}

.custom-tag-form {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 5px;
  pointer-events: auto; /* 确保鼠标事件不会透传 */
}

.custom-tag-form input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 20px;
  font-size: 13px;
  background-color: white;
  color: var(--text-color);
  pointer-events: auto; /* 确保鼠标事件不会透传 */
}

.dark-mode .custom-tag-form input {
  background-color: rgba(40, 40, 40, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e0e0e0;
}

.custom-tag-actions {
  display: flex;
  gap: 5px;
  pointer-events: auto; /* 确保鼠标事件不会透传 */
}

.custom-tag-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 26px;
  border: none;
  border-radius: 50%;
  background-color: rgba(88, 76, 228, 0.1);
  color: var(--primary-color);
  cursor: pointer;
  transition: all 0.2s ease;
  pointer-events: auto; /* 确保鼠标事件不会透传 */
}

.custom-tag-btn:hover {
  background-color: rgba(88, 76, 228, 0.2);
  transform: scale(1.1);
}

.custom-tag-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.custom-tag-btn i {
  font-size: 14px;
}

.add-custom-tag-btn {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 6px 10px;
  border-radius: 20px;
  background-color: rgba(88, 76, 228, 0.08);
  color: var(--primary-color);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
  width: fit-content;
}

.add-custom-tag-btn:hover {
  background-color: rgba(88, 76, 228, 0.15);
  transform: translateY(-1px);
}

/* 删除之前的标签选择器样式 */
.tag-select {
  display: none;
}

/* 修复缺失的媒体查询 */
@media (max-width: 650px) {
  .task-form-container {
    flex-direction: column;
  }
  
  .task-modal, 
  .confirm-modal {
    width: 90%;
  }
  
  .task-summary {
    flex-direction: column;
    gap: 10px;
  }
}

.tag-option.selected .tag-delete-btn {
  color: white;
  background-color: rgba(243, 66, 66, 0.25);
}

.tag-option.selected .tag-delete-btn:hover {
  background-color: rgba(243, 66, 66, 0.4);
}

/* 任务弹窗中到期日期区域向上移动 */
.duedate-group {
  margin-top: -12px; /* 将margin修改为-12px，使其向上移动，减少与上方时间输入框的间距 */
}

.task-completed {
  background-color: rgba(0, 0, 0, 0.02);
}

.dark-mode .task-completed {
  background-color: rgba(255, 255, 255, 0.02);
}

.task-title-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
}

.task-remove-time {
  color: #ff6b6b;
  font-size: 11px;
  display: flex;
  align-items: center;
  padding: 2px 6px;
  background-color: rgba(255, 107, 107, 0.1);
  border-radius: 12px;
  margin-left: 0;
  white-space: nowrap;
  margin-top: -3px; /* 向上移动3像素 */
  transform: translateY(-1px); /* 额外向上移动1像素，更精细的调整 */
}

/* AI建议卡片样式 */
.ai-loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 180px;
  color: var(--text-secondary);
}

.ai-loading-indicator {
  margin-bottom: 10px;
}

.ai-loading-indicator i {
  font-size: 32px;
  color: var(--primary-color);
  opacity: 0.7;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.rotating {
  animation: rotate 1.5s linear infinite;
}

.ai-loading-text {
  font-size: 14px;
}

.ai-refresh-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 10px;
  padding: 8px 0;
  border-radius: 6px;
  background-color: rgba(88, 76, 228, 0.05);
  color: var(--primary-color);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.ai-refresh-btn:hover {
  background-color: rgba(88, 76, 228, 0.1);
  transform: translateY(-2px);
}

.ai-refresh-btn i {
  font-size: 16px;
  margin-right: 5px;
}

.ai-generate-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 15px;
  padding: 10px 16px;
  border-radius: 20px;
  background-color: var(--primary-color);
  color: white;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: 0 3px 6px rgba(88, 76, 228, 0.2);
}

.ai-generate-btn:hover {
  background-color: var(--primary-color-dark);
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(88, 76, 228, 0.3);
}

.ai-generate-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 4px rgba(88, 76, 228, 0.2);
}

.ai-generate-btn i {
  font-size: 16px;
  margin-right: 6px;
}

.empty-state.ai-empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 12px 0;
  color: #757575;
  text-align: center;
}

.empty-illustration {
  width: 60px;
  height: 60px;
  margin-bottom: 12px;
  opacity: 0.8;
}

.empty-text {
  font-size: 14px;
  opacity: 0.8;
  margin-bottom: 12px;
}

.minimal-btn {
  margin-top: 5px;
  padding: 8px 16px;
  border-radius: 6px;
  background-color: #f5f5f5;
  color: #333333;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.15s ease;
  border: 1px solid #e0e0e0;
}

.dark-mode .minimal-btn {
  background-color: #2c2c2c;
  color: #e0e0e0;
  border: 1px solid #3c3c3c;
}

.minimal-btn:hover {
  background-color: #eeeeee;
}

.dark-mode .minimal-btn:hover {
  background-color: #383838;
}

.minimal-btn:active {
  background-color: #e8e8e8;
}

.dark-mode .minimal-btn:active {
  background-color: #444444;
}

.minimal-refresh-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 10px;
  padding: 6px 0;
  border-radius: 6px;
  background-color: rgba(0, 0, 0, 0.03);
  color: #555555;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid rgba(0, 0, 0, 0.05);
}

.minimal-refresh-btn:hover {
  background-color: rgba(0, 0, 0, 0.05);
  transform: translateY(-1px);
  color: #333333;
}

.minimal-refresh-btn i {
  font-size: 14px;
  margin-right: 5px;
}

.minimal-clear-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 10px;
  padding: 6px 0;
  border-radius: 6px;
  background-color: rgba(243, 66, 66, 0.15);
  color: #f34242;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid rgba(243, 66, 66, 0.25);
}

.minimal-clear-btn:hover {
  background-color: rgba(243, 66, 66, 0.25);
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(243, 66, 66, 0.2);
}

.minimal-clear-btn i {
  font-size: 16px;
  margin-right: 5px;
}

.minimal-btn-group {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}

.minimal-btn-group .minimal-refresh-btn,
.minimal-btn-group .minimal-clear-btn {
  flex: 1;
  margin-top: 0;
}

/* 统一所有输入元素的样式 */
.form-group input,
.form-group select,
.tag-selector .select-trigger,
.priority-selector {
  width: 100%;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 5px;
  transition: all 0.2s ease;
  box-sizing: border-box;
}

.form-group input {
  padding: 8px 12px;
  font-size: 14px;
  background-color: white;
  color: var(--text-color);
  height: 38px; /* 统一高度 */
}

/* 单独调整日期和时间输入框的内部文本位置 */
.form-group input[type="date"],
.form-group input[type="time"] {
  padding: 8px 10px;
  text-align: left;
}

.dark-mode .form-group input,
.dark-mode .form-group select,
.dark-mode .tag-selector .select-trigger,
.dark-mode .priority-selector {
  background-color: rgba(40, 40, 40, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e0e0e0;
}

.dark-mode .priority-option.active {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  border: none;
}

/* 单独定义优先级选择器，移除边框 */
.priority-selector {
  width: 100%;
  border: none !important;
  border-radius: 5px;
  transition: all 0.2s ease;
  box-sizing: border-box;
  background-color: transparent;
  display: flex;
  gap: 10px;
  align-items: center; /* 垂直居中 */
}

.dark-mode .priority-selector {
  background-color: transparent !important;
  border: none !important;
  border-color: transparent !important;
}

/* 统一输入元素的样式 - 不包括优先级选择器 */
.form-group input,
.form-group select,
.tag-selector .select-trigger {
  width: 100%;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 5px;
  transition: all 0.2s ease;
  box-sizing: border-box;
}

/* 暗黑模式输入元素样式 - 不包括优先级选择器 */
.dark-mode .form-group input,
.dark-mode .form-group select,
.dark-mode .tag-selector .select-trigger {
  background-color: rgba(40, 40, 40, 0.6);
  border-color: rgba(255, 255, 255, 0.1);
  color: #e0e0e0;
}

/* -------------- 一言分类菜单样式 -------------- */
.hitokoto-menu {
  position: absolute;
  background-color: white;
  border-radius: 12px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08), 0 1px 6px rgba(0, 0, 0, 0.05);
  padding: 8px 0;
  z-index: 12000;
  min-width: 140px;
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.12);
  overflow: hidden;
  transform-origin: top left;
  animation: hitokoto-menu-in 0.2s cubic-bezier(0.2, 0, 0.13, 1.5);
  max-height: 320px;
  overflow-y: auto;
  scrollbar-width: thin;
}

.hitokoto-menu::-webkit-scrollbar {
  width: 4px;
}

.hitokoto-menu::-webkit-scrollbar-thumb {
  background: rgba(88, 76, 228, 0.2);
  border-radius: 4px;
}

.hitokoto-menu::-webkit-scrollbar-thumb:hover {
  background: rgba(88, 76, 228, 0.4);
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
  color: var(--text-secondary);
  padding: 6px 12px;
  margin-bottom: 2px;
  font-weight: 500;
  border-bottom: 1px solid rgba(0, 0, 0, 0.04);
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
  background: rgba(88, 76, 228, 0.05);
}

.hitokoto-menu-item-active {
  color: var(--primary-color);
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
  background-color: rgba(0, 0, 0, 0.1);
  border-radius: 10px;
  transition: background-color 0.2s ease;
  flex-shrink: 0;
}

.hitokoto-menu-item-active .hitokoto-switch {
  background-color: rgba(88, 76, 228, 0.5);
}

.hitokoto-switch-slider {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 12px;
  height: 12px;
  background-color: white;
  border-radius: 50%;
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.hitokoto-switch-slider.active {
  transform: translateX(12px);
}

.dark-mode .hitokoto-menu {
  background-color: rgba(42, 42, 42, 0.9);
  backdrop-filter: blur(12px);
  border-color: rgba(255, 255, 255, 0.06);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2), 0 1px 6px rgba(0, 0, 0, 0.15);
  color: #e0e0e0;
}

.dark-mode .hitokoto-menu-title {
  border-bottom-color: rgba(255, 255, 255, 0.06);
}

.dark-mode .hitokoto-menu-item:hover {
  background: rgba(88, 76, 228, 0.12);
}

.dark-mode .hitokoto-switch {
  background-color: rgba(255, 255, 255, 0.1);
}

.dark-mode .hitokoto-menu-item-active .hitokoto-switch {
  background-color: rgba(88, 76, 228, 0.7);
}

.dark-mode .hitokoto-switch-slider {
  background-color: #e0e0e0;
}
</style> 