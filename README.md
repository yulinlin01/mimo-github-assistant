# MiMo GitHub 智能助手

> 基于 Xiaomi MiMo 大模型的 GitHub 仓库智能分析 Agent，支持代码分析、Issue 智能分诊、文档自动生成和仓库健康度报告。

## ✨ 功能特性

- **🔍 仓库结构分析** — 自动扫描仓库目录结构，识别技术栈和架构模式
- **🐛 Issue 智能分诊** — 分析 Issue 内容，自动分类、评估优先级、给出修复建议
- **📝 README 生成** — 根据代码结构自动生成专业的项目文档
- **📊 仓库健康报告** — 从代码质量、活跃度、社区参与度等维度生成综合评估

## 🏗️ 架构设计

```
┌─────────────────────────────────────────┐
│           MiMo GitHub Assistant          │
├─────────┬──────────┬──────────┬─────────┤
│  Code   │  Issue   │   Doc    │ Health  │
│ Analyzer│ Triage   │Generator │Reporter │
├─────────┴──────────┴──────────┴─────────┤
│          Multi-Agent Orchestrator        │
├─────────────────────────────────────────┤
│     MiMo API (OpenAI-compatible)        │
├─────────────────────────────────────────┤
│         GitHub REST API                  │
└─────────────────────────────────────────┘
```

每个功能模块都是独立的 Agent，由 Orchestrator 统一调度，支持多步推理和上下文传递。

## 🚀 快速开始

### 环境要求

- Python 3.10+
- GitHub Personal Access Token（用于访问仓库数据）
- MiMo API Key（用于 AI 分析）

### 安装

```bash
git clone https://github.com/yulinlin01/mimo-github-assistant.git
cd mimo-github-assistant
```

### 配置

```bash
cp config.example.json config.json
# 编辑 config.json 填入你的 API Key
```

### 使用

```bash
# 分析仓库结构
python3 main.py analyze yulinlin01/mimo-github-assistant

# 分析 Issues
python3 main.py issues yulinlin01/mimo-github-assistant

# 生成 README
python3 main.py docs yulinlin01/mimo-github-assistant

# 生成健康报告
python3 main.py health yulinlin01/mimo-github-assistant

# 一键全套分析
python3 main.py full yulinlin01/mimo-github-assistant
```

## 📋 示例输出

```bash
$ python3 main.py analyze yulinlin01/mimo-github-assistant

🔍 正在分析仓库: yulinlin01/mimo-github-assistant
📦 技术栈: Python 3.12, Requests, OpenAI SDK
🏗️ 架构模式: Multi-Agent Pipeline
📁 代码文件: 12 个
⭐ Stars: 5 | Forks: 2
📊 代码质量评分: 8.5/10
```

## 🛠️ 技术细节

- **MiMo API 调用**: 通过 OpenAI-compatible 接口，支持长上下文推理
- **多 Agent 协作**: 每个分析任务由独立 Agent 处理，Orchestrator 负责任务编排和结果聚合
- **增量分析**: 支持缓存机制，避免重复分析相同内容
- **Token 消耗优化**: 智能截断和摘要机制，在保证分析质量的同时控制 Token 用量

## 📄 License

MIT License
