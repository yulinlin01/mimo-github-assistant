"""Issue 智能分诊 Agent - 分类、优先级评估、修复建议"""

SEVERITY_KEYWORDS = {
    "critical": ["crash", "崩溃", "data loss", "数据丢失", "security", "安全", "vulnerability", "漏洞"],
    "high": ["bug", "error", "异常", "失败", "broken", "regression", "回归"],
    "medium": ["performance", "性能", "slow", "慢", "optimize", "优化", "leak", "泄漏"],
    "low": ["feature", "功能", "enhancement", "enhance", "improve", "改进", "suggestion", "建议", "docs", "文档"],
}

CATEGORY_KEYWORDS = {
    "bug": ["bug", "error", "crash", "异常", "报错", "失败", "broken", "issue"],
    "feature": ["feature", "功能", "需求", "request", "add", "新增", "support", "支持"],
    "docs": ["docs", "document", "文档", "readme", "说明"],
    "question": ["how", "怎么", "为什么", "why", "question", "问题", "help", "求助"],
    "refactor": ["refactor", "重构", "cleanup", "清理", "优化"],
}


class IssueTriageAgent:
    """Issue 智能分诊: 自动分类、评估优先级、生成修复建议"""
    
    def __init__(self, mimo_client, github_client):
        self.mimo = mimo_client
        self.github = github_client
    
    def analyze_issues(self, repo: str, limit: int = 10) -> str:
        """分析仓库 Issues"""
        print(f"🐛 正在分析 Issues: {repo} (最近 {limit} 个)")
        
        issues = self.github.get_issues(repo, state="open", limit=limit)
        
        if not issues:
            return f"✅ 仓库 {repo} 没有开放的 Issues"
        
        results = []
        results.append(f"# 🐛 Issue 分诊报告: {repo}")
        results.append(f"共分析 {len(issues)} 个开放 Issues\n")
        
        for issue in issues:
            analysis = self._analyze_single(issue)
            results.append(self._format_issue(issue, analysis))
        
        # 汇总统计
        stats = self._aggregate_stats(issues)
        results.append("\n## 📊 汇总统计")
        results.append(f"- 严重 Issues (Critical/High): {stats['critical_high']}")
        results.append(f"- 中等优先级: {stats['medium']}")
        results.append(f"- 低优先级: {stats['low']}")
        results.append(f"- Bug 类型: {stats['categories'].get('bug', 0)}")
        results.append(f"- 功能请求: {stats['categories'].get('feature', 0)}")
        
        return "\n".join(results)
    
    def _analyze_single(self, issue: dict) -> dict:
        """分析单个 Issue"""
        title = issue.get("title", "")
        body = issue.get("body", "") or ""
        labels = [l["name"] for l in issue.get("labels", [])]
        
        # 本地规则分析
        severity = self._detect_severity(title, body, labels)
        category = self._detect_category(title, body, labels)
        
        # AI 增强分析
        ai_suggestion = ""
        if self.mimo.enabled:
            ai_suggestion = self.mimo.analyze_issue(title, body, labels)
        
        return {
            "severity": severity,
            "category": category,
            "ai_suggestion": ai_suggestion,
        }
    
    def _detect_severity(self, title: str, body: str, labels: list) -> str:
        """检测严重程度"""
        text = (title + " " + body + " " + " ".join(labels)).lower()
        
        for level, keywords in SEVERITY_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                return level
        return "medium"
    
    def _detect_category(self, title: str, body: str, labels: list) -> str:
        """检测 Issue 类型"""
        text = (title + " " + body + " " + " ".join(labels)).lower()
        
        for cat, keywords in CATEGORY_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                return cat
        return "other"
    
    def _format_issue(self, issue: dict, analysis: dict) -> str:
        """格式化单个 Issue 分析结果"""
        severity_emoji = {
            "critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"
        }
        
        lines = [
            f"### #{issue['number']} {issue['title']}",
            f"- **严重程度**: {severity_emoji.get(analysis['severity'], '⚪')} {analysis['severity'].upper()}",
            f"- **类型**: {analysis['category']}",
            f"- **创建者**: {issue['user']['login']}",
            f"- **标签**: {', '.join(l['name'] for l in issue.get('labels', [])) or '无'}",
            f"- **链接**: {issue['html_url']}",
        ]
        
        if analysis["ai_suggestion"]:
            lines.append(f"\n**AI 建议**:\n{analysis['ai_suggestion']}")
        
        lines.append("")
        return "\n".join(lines)
    
    def _aggregate_stats(self, issues: list) -> dict:
        """汇总统计"""
        stats = {"critical_high": 0, "medium": 0, "low": 0, "categories": {}}
        
        for issue in issues:
            title = issue.get("title", "")
            body = issue.get("body", "") or ""
            labels = [l["name"] for l in issue.get("labels", [])]
            
            sev = self._detect_severity(title, body, labels)
            cat = self._detect_category(title, body, labels)
            
            if sev in ("critical", "high"):
                stats["critical_high"] += 1
            elif sev == "medium":
                stats["medium"] += 1
            else:
                stats["low"] += 1
            
            stats["categories"][cat] = stats["categories"].get(cat, 0) + 1
        
        return stats
