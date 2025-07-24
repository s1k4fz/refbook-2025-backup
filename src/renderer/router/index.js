import { createRouter, createWebHashHistory } from 'vue-router'

// 页面组件懒加载
const Dashboard = () => import('../views/Dashboard.vue')
const Refbook = () => import('../views/Refbook.vue')
const TeacherAI = () => import('../views/TeacherAI.vue')
const Profile = () => import('../views/Profile.vue')

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard,
    meta: {
      title: '仪表盘'
    }
  },
  {
    path: '/refbook',
    name: 'Refbook',
    component: Refbook,
    meta: {
      title: '个性化参考书'
    }
  },
  {
    path: '/teacherai',
    name: 'TeacherAI',
    component: TeacherAI,
    meta: {
      title: 'AI题目教学'
    }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: Profile,
    meta: {
      title: '用户中心'
    }
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

// 路由守卫 - 设置页面标题
router.beforeEach((to, from, next) => {
  if (to.meta.title) {
    document.title = `${to.meta.title} - Refbook`
  }
  next()
})

export default router 