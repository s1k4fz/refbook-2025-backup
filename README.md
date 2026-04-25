# Refbook

Refbook 是一款面向数学学习场景的 AI 桌面应用。用户输入题目后，系统通过 Python 侧的 Agents 工作流生成讲解，并把点、线、圆、函数、切线等数学对象转成 Mafs DSL，在左侧自由画板中实时渲染为可交互图形。

项目当前重点是“题目输入 -> 多智能体解题 -> 工具生成 DSL -> Electron/Vue 前端流式展示 -> Mafs 画板渲染”的本地闭环。

## 项目背景

这是 2025 年秋天做的一个实验性玩具项目，用来探索 AI 数学解题、多智能体工作流和交互式数学画板之间的结合方式。近期我正在以这个原型为灵感重新做一个新的项目，所以把这个老版本源码公开归档到 GitHub，供大家了解早期思路和技术尝试。

这个仓库不代表当前正在开发的新版本，也不承诺生产可用性或长期维护。

## 功能特性

- **自由画板教学**：在 `TeacherAI` 页面输入数学题，右侧显示 AI 讲解，左侧使用 Mafs 渲染图形。
- **数学绘图工具链**：Python Agent 可调用点、可拖拽点、直线、圆、函数、隐函数、多边形、切线等工具，输出统一 DSL 片段。
- **流式工作流桥接**：Electron 主进程启动 Python 子进程，按 JSON 行把模型输出、工具调用和错误事件转发给 Vue 渲染进程。
- **本地 DSL 编译与渲染**：前端加载 `mafs-main/src/dsl/compiler.ts`，用本地 Babel/React/Mafs 编译 DSL 并挂载到画板。
- **学习产品雏形**：包含仪表盘、参考书、书架、用户中心等页面，为后续个性化学习资料生成和进度管理预留结构。

## 技术栈

- 桌面端：Electron
- 前端：Vue 3、Vue Router、Pinia、Element Plus、Vite
- 可视化：Mafs、React、Math.js、Babel Standalone
- AI 工作流：Python、OpenAI Agents SDK、OpenAI/OpenRouter 兼容接口
- 打包：electron-builder

## 项目结构

```text
.
├── src/
│   ├── main/
│   │   ├── main.js          # Electron 主进程、窗口管理、Python 工作流桥接
│   │   └── preload.js       # 暴露安全 IPC API 给渲染进程
│   └── renderer/
│       ├── App.vue          # Vue 根组件
│       ├── main.js          # 渲染进程入口
│       ├── router/          # 页面路由
│       ├── views/           # 仪表盘、参考书、书架、自由画板、用户中心
│       ├── components/      # 通用组件
│       ├── services/        # 本地业务服务
│       └── public/dsl/      # 前端 DSL 编译器副本
├── openai-agents-python-main 2/
│   ├── src/agents/          # OpenAI Agents SDK 源码
│   └── workflows/
│       ├── agents/          # Solver/Explainer 等业务 Agent
│       ├── tools/           # Mafs DSL 绘图工具
│       ├── pipeline/        # Python JSON 行流式桥接入口
│       └── config/          # 模型提供方配置与示例
├── mafs-main/
│   ├── src/dsl/compiler.ts  # Mafs DSL 编译器
│   └── build/               # 前端运行时引用的 Mafs 本地构建产物
├── package.json
├── vite.config.js
└── README.md
```

## 快速开始

### 1. 安装 Node 依赖

```bash
npm install
```

### 2. 准备 Python 环境

自由画板的 AI 工作流位于 `openai-agents-python-main 2/workflows/`。开发时建议在该目录下创建独立虚拟环境，并安装 Agents SDK 所需依赖。

```bash
cd "openai-agents-python-main 2"
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

如果你使用 Windows，请把激活命令换成：

```bash
.venv\Scripts\activate
```

### 3. 配置模型网关

真实密钥文件不会提交到 Git。请复制示例配置并填入自己的 API Key：

```bash
cp "openai-agents-python-main 2/workflows/config/api_config.example.json" \
   "openai-agents-python-main 2/workflows/config/api_config.json"
```

然后编辑 `openai-agents-python-main 2/workflows/config/api_config.json`：

- `base_url`：OpenAI/OpenRouter 兼容接口地址
- `api_key`：你的模型网关密钥
- `default_model`：默认模型名称
- `api_mode`：当前工作流推荐使用 `chat_completions`

### 4. 启动桌面应用

```bash
npm run dev
```

该命令会同时启动 Vite 渲染进程和 Electron 主进程。默认开发地址为 `http://127.0.0.1:3000`。

## 常用命令

```bash
npm run dev              # 启动开发环境
npm run build            # 构建渲染进程与主进程
npm run dist             # 打包桌面应用
npm run lint             # 运行 ESLint 并自动修复
```

可单独验证 Python 工作流：

```bash
"openai-agents-python-main 2/.venv/bin/python" \
  "openai-agents-python-main 2/workflows/pipeline/bridge_json.py" \
  "求直线 y=2x+1 与坐标轴的交点，并画图"
```

## 核心数据流

```text
用户输入题目
  -> Vue TeacherAI 页面
  -> preload 暴露的 electronAPI.startWorkflow
  -> Electron 主进程 workflow-start IPC
  -> spawn Python bridge_json.py
  -> Agents SDK 流式运行 Solver Agent
  -> 工具输出 Mafs DSL 片段
  -> Electron 按 JSON 行转发事件
  -> Vue 聊天气泡增量更新 + Mafs 画板编译渲染
```

## GitHub 上传注意事项

以下内容属于本地环境、密钥或非代码资料，默认不会上传：

- `.venv/`、`node_modules/`、`src/renderer/.vite/`
- `.env*`
- `.cursor/`
- `openai-agents-python-main 2/workflows/config/api_config.json`
- 聊天记录、会议记录、开发文档等本地资料

如果需要共享配置结构，请只提交 `api_config.example.json`，不要提交真实 API Key。

## 当前状态

项目仍处于原型与本地集成阶段。自由画板与 Python Agents 工作流已经形成可运行闭环，参考书生成、书架管理和用户中心仍以界面与本地状态为主，后续可继续接入真实后端、持久化存储和更完整的教学工作流。