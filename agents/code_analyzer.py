"""代码分析 Agent - 扫描仓库结构和技术栈"""

from pathlib import Path


# 常见技术栈识别规则
TECH_STACK_MAP = {
    ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript",
    ".go": "Go", ".rs": "Rust", ".java": "Java", ".rb": "Ruby",
    ".php": "PHP", ".cs": "C#", ".swift": "Swift", ".kt": "Kotlin",
    ".vue": "Vue.js", ".jsx": "React", ".tsx": "React+TS",
    ".dart": "Dart/Flutter", ".sol": "Solidity",
}

CONFIG_INDICATORS = {
    "package.json": "Node.js", "requirements.txt": "Python",
    "pyproject.toml": "Python", "Cargo.toml": "Rust",
    "go.mod": "Go", "pom.xml": "Java (Maven)", "build.gradle": "Java (Gradle)",
    "Gemfile": "Ruby", "composer.json": "PHP", "pubspec.yaml": "Dart/Flutter",
    "docker-compose.yml": "Docker Compose", "Dockerfile": "Docker",
    ".github/workflows": "GitHub Actions", "Makefile": "Make",
    "tsconfig.json": "TypeScript", "vite.config": "Vite",
    "next.config": "Next.js", "nuxt.config": "Nuxt.js",
}


class CodeAnalyzerAgent:
    """代码分析 Agent: 扫描仓库结构、识别技术栈、评估代码质量"""
    
    def __init__(self, mimo_client, github_client):
        self.mimo = mimo_client
        self.github = github_client
    
    def analyze(self, repo: str) -> dict:
        """执行完整仓库分析"""
        print(f"🔍 正在分析仓库: {repo}")
        
        # 获取基本信息
        repo_info = self.github.get_repo(repo)
        languages = self.github.get_languages(repo)
        
        # 获取目录树
        tree_data = self.github.get_tree(repo)
        tree = tree_data.get("tree", [])
        
        # 分析技术栈
        tech_stack = self._detect_tech_stack(tree)
        
        # 获取关键文件
        key_files = self._get_key_files(repo, tree)
        
        # 代码统计
        stats = self._compute_stats(tree, languages)
        
        # AI 增强分析
        ai_analysis = ""
        if self.mimo.enabled:
            structure = self._format_tree(tree[:100])
            ai_analysis = self.mimo.analyze_code(
                json.dumps({"structure": structure, "languages": languages}, ensure_ascii=False),
                f"请分析这个 GitHub 仓库 {repo} 的架构模式、技术选型优劣，并给出改进建议。"
            )
        
        return {
            "repo_info": {
                "name": repo_info["name"],
                "full_name": repo_info["full_name"],
                "description": repo_info.get("description", ""),
                "language": repo_info.get("language", ""),
                "stars": repo_info.get("stargazers_count", 0),
                "forks": repo_info.get("forks_count", 0),
                "open_issues": repo_info.get("open_issues_count", 0),
                "created_at": repo_info.get("created_at", ""),
                "updated_at": repo_info.get("updated_at", ""),
                "default_branch": repo_info.get("default_branch", "main"),
                "license": (repo_info.get("license") or {}).get("spdx_id", "N/A"),
            },
            "languages": languages,
            "tech_stack": tech_stack,
            "stats": stats,
            "key_files": {k: v[:3000] for k, v in key_files.items()},
            "ai_analysis": ai_analysis,
        }
    
    def _detect_tech_stack(self, tree: list) -> list:
        """识别技术栈"""
        found = set()
        file_names = set()
        
        for item in tree:
            path = item.get("path", "")
            name = Path(path).name
            file_names.add(name)
            
            # 按文件扩展名识别
            for ext, tech in TECH_STACK_MAP.items():
                if path.endswith(ext):
                    found.add(tech)
            
            # 按配置文件识别
            for indicator, tech in CONFIG_INDICATORS.items():
                if indicator in path:
                    found.add(tech)
        
        return sorted(found)
    
    def _get_key_files(self, repo: str, tree: list) -> dict:
        """获取关键文件内容"""
        key_patterns = [
            "README.md", "readme.md", "README.rst",
            "pyproject.toml", "package.json", "Cargo.toml", "go.mod",
            "Makefile", "docker-compose.yml", "Dockerfile",
            ".env.example", "config.example.json",
        ]
        
        files = {}
        tree_paths = {item["path"] for item in tree}
        
        for pattern in key_patterns:
            if pattern in tree_paths:
                content = self.github.get_file_content(repo, pattern)
                if content:
                    files[pattern] = content
        
        return files
    
    def _compute_stats(self, tree: list, languages: dict) -> dict:
        """计算代码统计"""
        total_files = len([t for t in tree if t.get("type") == "blob"])
        total_dirs = len([t for t in tree if t.get("type") == "tree"])
        total_size = sum(t.get("size", 0) for t in tree if t.get("type") == "blob")
        
        # 按扩展名统计
        ext_count = {}
        for item in tree:
            if item.get("type") == "blob":
                ext = Path(item.get("path", "")).suffix or "(no ext)"
                ext_count[ext] = ext_count.get(ext, 0) + 1
        
        top_extensions = sorted(ext_count.items(), key=lambda x: -x[1])[:10]
        
        return {
            "total_files": total_files,
            "total_dirs": total_dirs,
            "total_size_kb": total_size // 1024,
            "top_extensions": dict(top_extensions),
            "language_percent": self._calc_percent(languages),
        }
    
    def _calc_percent(self, languages: dict) -> dict:
        """计算语言占比"""
        total = sum(languages.values())
        if not total:
            return {}
        return {k: round(v / total * 100, 1) for k, v in sorted(
            languages.items(), key=lambda x: -x[1]
        )[:5]}
    
    def _format_tree(self, tree: list) -> str:
        """格式化目录树为可读字符串"""
        lines = []
        for item in tree:
            indent = "  " * (item.get("path", "").count("/"))
            name = Path(item.get("path", "")).name
            icon = "📁" if item.get("type") == "tree" else "📄"
            lines.append(f"{indent}{icon} {name}")
        return "\n".join(lines)


# 需要在顶层引入
import json
