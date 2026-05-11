"""Multi-Agent 编排器 - 统一调度各分析 Agent"""

import json
import os
from datetime import datetime
from pathlib import Path

from agents.code_analyzer import CodeAnalyzerAgent
from agents.issue_triage import IssueTriageAgent
from agents.doc_generator import DocGeneratorAgent
from agents.health_reporter import HealthReporterAgent


class Orchestrator:
    """Multi-Agent 编排器: 统一调度代码分析、Issue 分诊、文档生成、健康报告"""
    
    def __init__(self, mimo_client, github_client):
        self.mimo = mimo_client
        self.github = github_client
        
        self.code_analyzer = CodeAnalyzerAgent(mimo_client, github_client)
        self.issue_triage = IssueTriageAgent(mimo_client, github_client)
        self.doc_generator = DocGeneratorAgent(mimo_client, github_client)
        self.health_reporter = HealthReporterAgent(mimo_client, github_client)
    
    def analyze_repo(self, repo: str) -> str:
        """执行仓库结构分析"""
        result = self.code_analyzer.analyze(repo)
        return self._format_analysis(result)
    
    def full_analysis(self, repo: str, output_dir: str = "./output") -> str:
        """执行全套分析"""
        print(f"🚀 开始全套分析: {repo}")
        print("=" * 50)
        
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        repo_name = repo.replace("/", "_")
        
        results = {}
        
        # 1. 代码分析
        print("\n[1/4] 🔍 代码结构分析...")
        results["analysis"] = self.code_analyzer.analyze(repo)
        analysis_text = self._format_analysis(results["analysis"])
        self._save(output_dir, f"{repo_name}_analysis_{timestamp}.md", analysis_text)
        print("  ✅ 完成")
        
        # 2. Issue 分诊
        print("\n[2/4] 🐛 Issue 智能分诊...")
        issues_text = self.issue_triage.analyze_issues(repo)
        self._save(output_dir, f"{repo_name}_issues_{timestamp}.md", issues_text)
        print("  ✅ 完成")
        
        # 3. 文档生成
        print("\n[3/4] 📝 文档生成...")
        docs_text = self.doc_generator.generate_readme(repo)
        self._save(output_dir, f"{repo_name}_readme_{timestamp}.md", docs_text)
        print("  ✅ 完成")
        
        # 4. 健康报告
        print("\n[4/4] 📊 健康报告...")
        health_text = self.health_reporter.generate_report(repo)
        self._save(output_dir, f"{repo_name}_health_{timestamp}.md", health_text)
        print("  ✅ 完成")
        
        # 生成汇总
        summary = self._generate_summary(repo, results["analysis"])
        self._save(output_dir, f"{repo_name}_summary_{timestamp}.md", summary)
        
        print("\n" + "=" * 50)
        print(f"📁 所有报告已保存到: {output_dir}/")
        
        return summary
    
    def _format_analysis(self, data: dict) -> str:
        """格式化代码分析结果"""
        info = data["repo_info"]
        stats = data["stats"]
        tech = data["tech_stack"]
        langs = data["languages"]
        
        lines = [
            f"# 🔍 仓库分析报告: {info['full_name']}",
            "",
            f"## 基本信息",
            f"| 指标 | 值 |",
            f"|------|-----|",
            f"| 描述 | {info['description'] or 'N/A'} |",
            f"| 主语言 | {info['language'] or 'N/A'} |",
            f"| Stars | ⭐ {info['stars']} |",
            f"| Forks | 🍴 {info['forks']} |",
            f"| Open Issues | 📋 {info['open_issues']} |",
            f"| 许可证 | {info['license']} |",
            f"| 创建时间 | {info['created_at'][:10]} |",
            f"| 最后更新 | {info['updated_at'][:10]} |",
            "",
            f"## 技术栈",
            f"{' | '.join(tech) if tech else '未识别'}",
            "",
            f"## 语言构成",
        ]
        
        for lang, pct in stats.get("language_percent", {}).items():
            bar = "█" * int(pct / 5)
            lines.append(f"- {lang}: {bar} {pct}%")
        
        lines.extend([
            "",
            f"## 代码统计",
            f"- 📄 文件数: {stats['total_files']}",
            f"- 📁 目录数: {stats['total_dirs']}",
            f"- 💾 总大小: {stats['total_size_kb']} KB",
            "",
            f"## 高频文件类型",
        ])
        
        for ext, count in stats.get("top_extensions", {}).items():
            lines.append(f"- `{ext}`: {count} 个")
        
        if data.get("ai_analysis"):
            lines.extend(["", "## 🤖 AI 分析", data["ai_analysis"]])
        
        return "\n".join(lines)
    
    def _generate_summary(self, repo: str, analysis: dict) -> str:
        """生成全套分析汇总"""
        info = analysis["repo_info"]
        return f"""# 📋 全套分析汇总: {repo}

分析时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## 仓库概览
- **名称**: {info['full_name']}
- **描述**: {info['description'] or 'N/A'}
- **Stars**: {info['stars']} | **Forks**: {info['forks']}
- **技术栈**: {', '.join(analysis['tech_stack'])}

## 生成的报告
1. 📁 `*_analysis.md` — 代码结构分析
2. 🐛 `*_issues.md` — Issue 智能分诊
3. 📝 `*_readme.md` — 自动生成的 README
4. 📊 `*_health.md` — 仓库健康报告

## 工具信息
- **AI 模型**: {'MiMo-V2.5-Pro (AI 增强模式)' if self.mimo.enabled else '本地规则分析 (无 AI)'}
- **分析引擎**: MiMo GitHub Assistant v1.0
"""
    
    def _save(self, output_dir: str, filename: str, content: str):
        """保存文件"""
        path = Path(output_dir) / filename
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  💾 已保存: {path}")
