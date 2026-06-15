# 🎬 豆瓣影评数据实验平台

基于 Python Sanic 框架开发的 Web 自动化实验平台，集成了数据爬取、深度学习情感分析、中文词云生成与数据导出等功能。

## 📌 核心功能

| 功能 | 说明 |
|------|------|
| 🔍 数据爬取 | 根据电影ID自动爬取豆瓣短评，支持分页抓取与Cookie认证 |
| 📂 数据上传 | 支持手动上传本地 JSON 格式影评数据 |
| 🧠 情感分析 | 调用阿里 StructBERT 模型进行中文情感正负向分类 |
| 📊 可视化展示 | 生成情感分布柱状图与关键词词云图 |
| 📦 一键打包 | 将分析结果打包为 ZIP 下载 |
| 📄 CSV导出 | 将影评数据转换为 CSV 格式下载 |

## 🚀 快速开始

### 环境要求

- Python 3.11+
- Conda（推荐）或 pip

### 安装与运行

```bash
# 1. 创建并激活 conda 环境
conda create -n 爬虫_env python=3.11 -y
conda activate 爬虫_env

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动服务
python app.py

# 4. 访问界面
# 浏览器打开 http://127.0.0.1:8000
```

## 📖 使用流程

1. **获取数据**：输入豆瓣电影 ID 点击"开始抓取"，或直接上传本地 JSON 文件
2. **启动分析**：点击"启动分析"按钮，首次运行会自动下载约 390MB 的 StructBERT 模型权重
3. **查看结果**：页面下方会自动刷新并展示情感分布柱状图和词云图
4. **导出下载**：点击"打包下载"获取 ZIP 图表包，或点击"导出 CSV"获取结构化数据

## 📂 项目结构

```
可视化爬虫-最终版/
├── app.py                  # 应用入口，定义路由与主页面
├── config.py               # 全局配置（路径、模型、Sanic实例）
├── requirements.txt        # Python 依赖清单（72个包）
├── .gitignore              # Git 版本控制忽略规则
│
├── blueprints/             # 业务逻辑模块（Sanic 蓝图）
│   ├── __init__.py
│   ├── crawler.py          # 爬虫模块：豆瓣影评数据抓取与上传
│   ├── analysis.py         # 分析模块：情感分析与可视化生成
│   └── export.py           # 导出模块：ZIP 打包与 CSV 导出
│
├── assets/                 # 静态资源文件
│   ├── SimHei.ttf          # 中文字体（Matplotlib/WordCloud 绘图用）
│   └── stopwords.txt       # 中文停用词表（词云过滤用）
│
├── docs/                   # 项目文档
│   ├── README.md           # 项目说明（本文件）
│   ├── 报告材料.md          # 课程报告材料
│   ├── 前端改进.md          # 前端 UI 设计规范
│   └── 项目要求.md          # 课程实验要求
│
├── output/                 # 数据输出目录（运行时生成）
│   ├── movies_raw.json     # 爬取/上传的原始影评数据
│   ├── movies_comments.csv # 导出的 CSV 格式影评数据
│   └── analysis_report.zip # 打包的可视化图表
│
└── static/                 # Web 静态资源目录（运行时生成）
    ├── summary_bar_chart.png    # 情感分布柱状图
    └── {电影名}_wc.png          # 各电影关键词词云图
```

## 🔌 API 接口

| 接口 | 方法 | URL | 说明 |
|------|------|-----|------|
| 爬取数据 | POST | `/api/crawl` | 在线爬取豆瓣影评 |
| 上传数据 | POST | `/api/upload` | 上传本地 JSON 文件 |
| 启动分析 | GET | `/api/analyze` | 执行情感分析与可视化 |
| 打包下载 | GET | `/api/download` | 下载图表 ZIP 包 |
| 导出CSV | GET | `/api/export_csv` | 下载 CSV 数据 |

## ⚠️ 注意事项

- **字体文件**：必须确保 `assets/SimHei.ttf` 存在，否则 Matplotlib 无法显示中文标题
- **模型运行**：默认检测 CUDA，若无 NVIDIA 显卡将自动在 CPU 上运行
- **反爬虫**：若在线抓取频繁失败，请在界面填入有效的豆瓣 Cookie
- **首次运行**：情感分析首次启动会自动下载约 390MB 模型权重，请耐心等待

## 🛠️ 技术栈

| 类别 | 技术 | 版本 |
|------|------|------|
| Web 框架 | Sanic | 25.12.0 |
| 爬虫 | Requests + BeautifulSoup4 | 2.33.1 / 4.14.3 |
| 情感分析 | ModelScope + StructBERT | 1.35.4 |
| 深度学习 | PyTorch | 2.8.0+cu129 |
| 可视化 | Matplotlib + WordCloud | 3.10.8 / 1.9.6 |
| 中文分词 | jieba | 0.42.1 |

## 📄 许可证

本项目仅供学术学习使用，爬取数据请遵守豆瓣平台的相关规定。
