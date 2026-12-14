# 简历RMS专家 - 猎头版

## 📋 项目介绍

基于RAG（检索增强生成）技术的本地部署简历分析与候选人管理系统，专为汽车与消费电子行业猎头设计。

## 🚀 快速开始

### ⭐ 一键启动（推荐，最简单）

1. 确保已安装 **Python 3.10+**（安装时务必勾选 **Add Python to PATH**）
2. **双击项目根目录的 `启动.bat`**
3. 脚本会自动依次完成：创建虚拟环境 → 安装依赖 → 启动服务 → 打开管理后台

启动后浏览器会自动打开管理后台：**http://localhost:8000/app**

> 使用期间请勿关闭标题为「简历RMS-后端服务」的黑色服务窗口。

### 环境要求

- Python 3.10+
- Chrome / Edge 浏览器
- 内存建议：16GB 以上（流畅），最低 8GB

### 手动启动（进阶）

```bash
# 1. 安装依赖
cd backend
pip install -r requirements.txt

# 2. 启动后端
python main.py
```

服务启动后访问：
- 管理后台：http://localhost:8000/app
- API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

### 安装 Chrome/Edge 扩展

1. 打开浏览器访问 `chrome://extensions/` 或 `edge://extensions/`
2. 开启右上角的**开发者模式**
3. 点击**加载已解压的扩展程序**
4. 选择项目根目录 `简历RMS专家（猎头版）`
5. 完成！

## 📂 项目结构

```
简历RMS专家（猎头版）/
├── backend/                      # Python后端服务
│   ├── app/
│   │   ├── api/                 # API路由
│   │   ├── core/                # 核心配置
│   │   └── services/            # 业务逻辑
│   ├── main.py                  # 服务入口
│   ├── requirements.txt         # 依赖列表
│   └── .env.example             # 环境变量示例
├── scripts/                      # 启动脚本
│   ├── install.bat
│   ├── start.bat
│   └── start-frontend.bat
├── 启动.bat                      # ⭐ 一键启动（双击即可）
├── .gitignore                    # Git 忽略规则（排除数据/虚拟环境）
├── manifest.json                # 浏览器扩展配置
├── background.js
├── content.js
├── popup.html
└── popup.js
```

## 🔌 API接口

### 候选人管理

| 方法 | 接口 | 说明 |
|------|------|------|
| GET | `/api/candidates` | 获取候选人列表 |
| GET | `/api/candidates/{id}` | 获取候选人详情 |
| POST | `/api/candidates` | 创建候选人 |
| PUT | `/api/candidates/{id}` | 更新候选人 |
| DELETE | `/api/candidates/{id}` | 删除候选人 |
| POST | `/api/candidates/batch` | 批量导入 |

### 搜索匹配

| 方法 | 接口 | 说明 |
|------|------|------|
| POST | `/api/search` | 搜索候选人 |
| GET | `/api/search/similar/{id}` | 找相似候选人 |
| GET | `/api/search/history` | 搜索历史 |

### Mapping规则

| 方法 | 接口 | 说明 |
|------|------|------|
| GET | `/api/mapping/titles` | 获取所有Title |
| POST | `/api/mapping/expand` | 扩展关键词 |
| GET | `/api/mapping/regions` | 获取区域映射 |
| GET | `/api/mapping/brands` | 获取品牌分类 |

### 文件处理

| 方法 | 接口 | 说明 |
|------|------|------|
| POST | `/api/upload/resume` | 上传简历 |
| POST | `/api/upload/resume/batch` | 批量上传 |
| GET | `/api/upload/export/excel` | 导出Excel |

## 📊 本地部署性能参考

| 硬件配置 | 性能表现 |
|---------|---------|
| 16GB 内存 | ✅ 流畅运行，支持同时开启其他程序 |
| 8-16GB 内存 | ✅ 可以运行，建议关闭不必要的程序 |
| 8GB 以下内存 | ⚠️ 不建议，可能卡顿 |

## 🎯 核心功能

1. **Title智能映射** - 支持同义词、职级扩展、中英文对应
2. **简历解析** - PDF/DOCX/TXT简历自动解析
3. **向量搜索** - RAG语义检索
4. **Excel导出** - 标准化导出格式
5. **Chrome/Edge扩展** - 招聘平台页面直接操作

## 📝 注意事项

- 首次启动时需要下载 m3e-base 模型（约 1GB）
- 所有数据存储在本地，不上传到云端
- 建议使用 Chrome 或 Edge 浏览器以获得最佳体验

## 📄 详细PRD

完整产品需求文档请查看：[PRD.md](./PRD.md)

## ☁️ 上传到 GitHub

本项目已内置 `.gitignore`（自动排除 `backend/data/`、`.venv/`、`*.db`、`.env` 等敏感/冗余文件）。

首次上传步骤：

```bash
# 在项目根目录执行
git init
git add .
git commit -m "初始化：简历RMS专家-猎头版"

# 在 GitHub 新建一个空仓库后，替换下面的地址
git remote add origin https://github.com/你的用户名/简历RMS专家.git
git branch -M main
git push -u origin main
```

> 后续更新只需：`git add .` → `git commit -m "说明"` → `git push`
