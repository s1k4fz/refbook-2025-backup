# Refbook - 新一代AI学习系统

> 基于多智能体协作的AI个性化学习内容生成平台

## 项目简介

Refbook 是一款革命性的AI学习系统，通过多智能体协作技术，为用户提供个性化的学习内容生成和题目教学服务。

### 核心功能

- **个性化参考书生成**: 通过多智能体协作，为用户量身定制"参考书"级别的学习资料
- **AI题目教学**: 多轮审校机制，提供高准确度的互动式题目讲解
- **学习进度管理**: 可视化学习进度，个性化学习计划
- **知识分享社区**: 用户分享优质学习资料

## 技术栈

- **前端框架**: Vue 3 + JavaScript
- **桌面端**: Electron
- **UI组件库**: Element Plus
- **状态管理**: Pinia
- **路由管理**: Vue Router
- **构建工具**: Vite
- **代码规范**: ESLint

## 项目结构

```
refbook/
├── src/
│   ├── main/                 # Electron主进程
│   │   └── main.js          # 主进程入口文件
│   └── renderer/            # Vue渲染进程
│       ├── views/           # 页面组件
│       ├── components/      # 通用组件
│       ├── router/          # 路由配置
│       ├── store/           # 状态管理
│       ├── App.vue          # 根组件
│       ├── main.js          # 渲染进程入口
│       └── index.html       # HTML模板
├── assets/                  # 静态资源
├── package.json             # 项目配置
├── vite.config.js          # Vite配置
└── README.md               # 项目说明
```

## 开发环境配置

### 安装依赖

```bash
npm install
```

### 启动开发服务器

```bash
npm run dev
```

### 构建生产版本

```bash
npm run build
```

### 打包桌面应用

```bash
npm run dist
```

## 开发规范

- 使用 ESLint 进行代码规范检查
- 组件命名采用 PascalCase
- 文件命名采用 kebab-case
- 提交信息遵循约定式提交规范

## 许可证

MIT License

## 贡献指南

欢迎提交 Issue 和 Pull Request 来帮助改进项目。 