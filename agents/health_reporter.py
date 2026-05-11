"""仓库健康报告 Agent - 多维度评估仓库质量"""

from datetime import datetime, timezone


class HealthReporterAgent:
    """仓库健康报告: 从多个维度评估仓库质量"""
    
    def __init__(self, mimo_client, github_client):
        self.mimo = mimo_client
        self.github = github_client
    
    def generate_report(self, repo: str) -> str:
        """生成仓库健康报告"""
        print(f"📊 正在生成健康报告: {repo}")
        
        repo_info = self.github.get_repo(repo)
        languages = self.github.get_languages(repo)
        commits = self.github.get_commits(repo, limit=30)
        contributors = self.github.get_contributors(repo, limit=10)
        tree_data = self.github.get_tree(repo)
        
        # 多维度评估
        analysis = {
            "activity": self._assess_activity(repo_info, commits),
            "community": self._assess_community(repo_info, contributors),
            "code_quality": self._assess_code_quality(tree_data.get("tree", []), languages),
            "documentation": self._assess_documentation(tree_data.get("tree", []), repo),
            "maintenance": self._assess_maintenance(repo_info, commits),
        }
        
        # 计算总分
        total_score = sum(v["score"] for v in analysis.values()) / len(analysis)
        
        if self.mimo.enabled:
            return self.mimo.generate_health_report(
                {
                    "name": repo_info["name"],
                    "full_name": repo_info["full_name"],
                    "description": repo_info.get("description", ""),
                    "stars": repo_info.get("stargazers_count", 0),
                    "forks": repo_info.get("forks_count", 0),
                },
                {"scores": analysis, "total": total_score},
            )
        
        return self._format_report(repo_info, analysis, total_score)
    
    def _assess_activity(self, repo_info: dict, commits: list) -> dict:
        """评估项目活跃度"""
        score = 50
        notes = []
        
        # 最近提交时间
        if commits:
            last_commit = commits[0].get("commit", {}).get("committer", {}).get("date", "")
            if last_commit:
                last_date = datetime.fromisoformat(last_commit.replace("Z", "+00:00"))
                days_ago = (datetime.now(timezone.utc) - last_date).days
                
                if days_ago <= 1:
                    score += 30
                    notes.append("最近 24 小时内有提交 ✅")
                elif days_ago <= 7:
                    score += 20
                    notes.append("最近一周内有提交")
                elif days_ago <= 30:
                    score += 10
                    notes.append("最近一月内有提交")
                else:
                    score -= 20
                    notes.append("⚠️ 超过一个月无提交")
        
        # 提交频率
        if len(commits) >= 20:
            score += 15
            notes.append(f"近 30 次提交记录充足")
        elif len(commits) >= 5:
            score += 5
        else:
            score -= 10
            notes.append("⚠️ 提交记录较少")
        
        return {"score": min(100, max(0, score)), "notes": notes}
    
    def _assess_community(self, repo_info: dict, contributors: list) -> dict:
        """评估社区参与度"""
        score = 50
        notes = []
        
        stars = repo_info.get("stargazers_count", 0)
        forks = repo_info.get("forks_count", 0)
        issues = repo_info.get("open_issues_count", 0)
        
        if stars >= 100:
            score += 25
            notes.append(f"⭐ {stars} Stars - 社区认可度高")
        elif stars >= 10:
            score += 10
            notes.append(f"⭐ {stars} Stars")
        else:
            notes.append(f"⭐ {stars} Stars - 项目较新")
        
        if forks >= 10:
            score += 15
            notes.append(f"🍴 {forks} Forks")
        elif forks >= 3:
            score += 5
        
        if len(contributors) >= 5:
            score += 15
            notes.append(f"👥 {len(contributors)} 位贡献者")
        elif len(contributors) >= 2:
            score += 5
        
        return {"score": min(100, max(0, score)), "notes": notes}
    
    def _assess_code_quality(self, tree: list, languages: dict) -> dict:
        """评估代码质量"""
        score = 50
        notes = []
        
        file_names = {item.get("path", "").split("/")[-1] for item in tree}
        
        # 有测试
        test_indicators = {"test", "tests", "spec", "specs", "__tests__", "pytest.ini", "jest.config"}
        if any(ind in " ".join(file_names).lower() for ind in test_indicators):
            score += 20
            notes.append("✅ 有测试代码")
        else:
            score -= 10
            notes.append("⚠️ 未发现测试代码")
        
        # 有 CI/CD
        paths = {item.get("path", "") for item in tree}
        if any(".github/workflows" in p for p in paths):
            score += 15
            notes.append("✅ 配置了 GitHub Actions")
        
        # 有 linting
        lint_indicators = {".eslintrc", ".pylintrc", ".flake8", "ruff.toml", ".prettierrc"}
        if lint_indicators & file_names:
            score += 10
            notes.append("✅ 配置了代码规范工具")
        
        # 有 LICENSE
        if any("LICENSE" in f.upper() for f in file_names):
            score += 10
            notes.append("✅ 有 LICENSE 文件")
        
        return {"score": min(100, max(0, score)), "notes": notes}
    
    def _assess_documentation(self, tree: list, repo: str) -> dict:
        """评估文档质量"""
        score = 50
        notes = []
        
        file_names = {item.get("path", "").split("/")[-1].lower() for item in tree}
        paths = {item.get("path", "").lower() for item in tree}
        
        if "readme.md" in file_names:
            score += 20
            notes.append("✅ 有 README.md")
        else:
            score -= 20
            notes.append("⚠️ 缺少 README.md")
        
        if any("contributing" in f for f in file_names):
            score += 10
            notes.append("✅ 有 CONTRIBUTING 指南")
        
        if any("docs" in p for p in paths):
            score += 15
            notes.append("✅ 有文档目录")
        
        if "changelog.md" in file_names or "changes.md" in file_names:
            score += 10
            notes.append("✅ 有变更日志")
        
        return {"score": min(100, max(0, score)), "notes": notes}
    
    def _assess_maintenance(self, repo_info: dict, commits: list) -> dict:
        """评估维护状态"""
        score = 50
        notes = []
        
        # Issue 响应
        issues = repo_info.get("open_issues_count", 0)
        if issues == 0:
            score += 15
            notes.append("✅ 无待处理 Issues")
        elif issues <= 5:
            score += 5
            notes.append(f"📋 {issues} 个开放 Issues")
        else:
            score -= 10
            notes.append(f"⚠️ {issues} 个开放 Issues 待处理")
        
        # 是否 archived
        if repo_info.get("archived"):
            score -= 30
            notes.append("⚠️ 仓库已归档")
        
        # Fork 情况
        if repo_info.get("fork"):
            score -= 10
            notes.append("📌 这是一个 Fork 仓库")
        
        return {"score": min(100, max(0, score)), "notes": notes}
    
    def _format_report(self, repo_info: dict, analysis: dict, total: float) -> str:
        """格式化健康报告"""
        lines = [
            f"# 📊 仓库健康报告: {repo_info['full_name']}",
            f"",
            f"## 总分: {total:.0f}/100 {self._score_bar(total)}",
            "",
        ]
        
        for dim, data in analysis.items():
            emoji = self._dim_emoji(dim)
            name = self._dim_name(dim)
            lines.append(f"### {emoji} {name}: {data['score']}/100 {self._score_bar(data['score'])}")
            for note in data["notes"]:
                lines.append(f"  - {note}")
            lines.append("")
        
        # 建议
        lines.append("## 💡 改进建议")
        weak_dims = [(d, v) for d, v in analysis.items() if v["score"] < 60]
        if weak_dims:
            for dim, data in sorted(weak_dims, key=lambda x: x[1]["score"]):
                lines.append(f"- **{self._dim_name(dim)}**: {'; '.join(data['notes'])}")
        else:
            lines.append("- 各维度表现良好，继续保持！")
        
        return "\n".join(lines)
    
    def _score_bar(self, score: float) -> str:
        """生成评分条"""
        filled = int(score / 10)
        return f"[{'█' * filled}{'░' * (10 - filled)}]"
    
    def _dim_emoji(self, dim: str) -> str:
        return {"activity": "🔄", "community": "👥", "code_quality": "✨",
                "documentation": "📚", "maintenance": "🔧"}.get(dim, "📊")
    
    def _dim_name(self, dim: str) -> str:
        return {"activity": "活跃度", "community": "社区参与", 
                "code_quality": "代码质量", "documentation": "文档完善度",
                "maintenance": "维护状态"}.get(dim, dim)
