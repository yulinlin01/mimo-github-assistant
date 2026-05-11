#!/usr/bin/env python3
"""
MiMo GitHub Assistant - 基于 Xiaomi MiMo 的 GitHub 仓库智能分析 Agent
支持: 代码分析 | Issue 分诊 | 文档生成 | 健康报告
"""

import argparse
import json
import sys
import os
from pathlib import Path

from agents.orchestrator import Orchestrator
from agents.code_analyzer import CodeAnalyzerAgent
from agents.issue_triage import IssueTriageAgent
from agents.doc_generator import DocGeneratorAgent
from agents.health_reporter import HealthReporterAgent
from utils.github_client import GitHubClient
from utils.mimo_client import MiMoClient


def load_config() -> dict:
    """加载配置文件"""
    config_path = Path(__file__).parent / "config.json"
    if not config_path.exists():
        print("❌ 未找到 config.json，请复制 config.example.json 并填入你的 API Key")
        print("   cp config.example.json config.json")
        sys.exit(1)
    
    with open(config_path) as f:
        config = json.load(f)
    
    # 支持环境变量覆盖
    config["mimo_api_key"] = os.environ.get("MIMO_API_KEY", config.get("mimo_api_key", ""))
    config["github_token"] = os.environ.get("GITHUB_TOKEN", config.get("github_token", ""))
    
    if not config["github_token"] or config["github_token"] == "YOUR_GITHUB_TOKEN":
        print("⚠️  未配置 GitHub Token，API 调用受限（每小时 60 次）")
        config["github_token"] = ""
    
    if not config["mimo_api_key"] or config["mimo_api_key"] == "YOUR_MIMO_API_KEY":
        print("⚠️  未配置 MiMo API Key，将使用本地分析模式（无 AI 增强）")
        config["mimo_api_key"] = ""
    
    return config


def create_clients(config: dict):
    """创建 API 客户端"""
    mimo = MiMoClient(
        api_key=config["mimo_api_key"],
        api_base=config.get("mimo_api_base", "https://api.xiaomimimo.com/v1"),
        model=config.get("mimo_model", "MiMo-V2.5-Pro"),
        max_tokens=config.get("max_tokens", 4096),
        temperature=config.get("temperature", 0.3),
    )
    github = GitHubClient(token=config.get("github_token", ""))
    return mimo, github


def cmd_analyze(args, mimo, github):
    """分析仓库结构"""
    orchestrator = Orchestrator(mimo, github)
    result = orchestrator.analyze_repo(args.repo)
    print(result)


def cmd_issues(args, mimo, github):
    """分析 Issues"""
    agent = IssueTriageAgent(mimo, github)
    result = agent.analyze_issues(args.repo, limit=args.limit)
    print(result)


def cmd_docs(args, mimo, github):
    """生成文档"""
    agent = DocGeneratorAgent(mimo, github)
    result = agent.generate_readme(args.repo)
    
    if args.output:
        with open(args.output, "w") as f:
            f.write(result)
        print(f"✅ 文档已保存到 {args.output}")
    else:
        print(result)


def cmd_health(args, mimo, github):
    """生成健康报告"""
    agent = HealthReporterAgent(mimo, github)
    result = agent.generate_report(args.repo)
    print(result)


def cmd_full(args, mimo, github):
    """全套分析"""
    orchestrator = Orchestrator(mimo, github)
    result = orchestrator.full_analysis(args.repo, output_dir=args.output_dir)
    print(result)


def main():
    parser = argparse.ArgumentParser(
        description="MiMo GitHub Assistant - 基于 MiMo 的 GitHub 智能分析 Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python3 main.py analyze owner/repo    分析仓库结构
  python3 main.py issues owner/repo     分析 Issues
  python3 main.py docs owner/repo       生成 README
  python3 main.py health owner/repo     生成健康报告
  python3 main.py full owner/repo       一键全套分析
        """,
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # analyze
    p_analyze = subparsers.add_parser("analyze", help="分析仓库结构")
    p_analyze.add_argument("repo", help="仓库路径，如 owner/repo")

    # issues
    p_issues = subparsers.add_parser("issues", help="分析 Issues")
    p_issues.add_argument("repo", help="仓库路径")
    p_issues.add_argument("--limit", type=int, default=10, help="分析 Issue 数量（默认 10）")

    # docs
    p_docs = subparsers.add_parser("docs", help="生成 README 文档")
    p_docs.add_argument("repo", help="仓库路径")
    p_docs.add_argument("--output", "-o", help="输出文件路径")

    # health
    p_health = subparsers.add_parser("health", help="生成仓库健康报告")
    p_health.add_argument("repo", help="仓库路径")

    # full
    p_full = subparsers.add_parser("full", help="全套分析（结构+Issues+文档+健康）")
    p_full.add_argument("repo", help="仓库路径")
    p_full.add_argument("--output-dir", "-o", default="./output", help="输出目录")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    config = load_config()
    mimo, github = create_clients(config)

    commands = {
        "analyze": cmd_analyze,
        "issues": cmd_issues,
        "docs": cmd_docs,
        "health": cmd_health,
        "full": cmd_full,
    }

    commands[args.command](args, mimo, github)


if __name__ == "__main__":
    main()
