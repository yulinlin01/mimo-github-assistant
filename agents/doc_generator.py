"""文档生成 Agent - 自动生成 README"""

from pathlib import Path


class DocGeneratorAgent:
    """文档生成 Agent: 根据仓库结构自动生成 README"""
    
    def __init__(self, mimo_client, github_client):
        self.mimo = mimo_client
        self.github = github_client
    
    def generate_readme(self, repo: str) -> str:
        """为仓库生成 README"""
        print(f"📝 正在为 {repo} 生成文档...")
        
        repo_info = self.github.get_repo(repo)
        tree_data = self.github.get_tree(repo)
        tree = tree_data.get("tree", [])
        languages = self.github.get_languages(repo)
        
        # 获取关键文件
        key_files = self._get_key_files(repo, tree)
        
        # 格式化目录结构
        structure = self._format_tree(tree[:80])
        
        if self.mimo.enabled:
            return self.mimo.generate_doc(
                {
                    "name": repo_info["name"],
                    "description": repo_info.get("description", ""),
                    "language": repo_info.get("language", ""),
                    "stargazers_count": repo_info.get("stargazers_count", 0),
                },
                structure,
                key_files,
            )
        
        # 无 AI 时生成基础 README
        return self._generate_basic(repo_info, structure, languages, key_files)
    
    def _get_key_files(self, repo: str, tree: list) -> dict:
        """获取关键文件"""
        patterns = ["README.md", "pyproject.toml", "package.json", "Cargo.toml", 
                     "go.mod", "Makefile", "Dockerfile"]
        tree_paths = {item["path"] for item in tree}
        files = {}
        for p in patterns:
            if p in tree_paths:
                content = self.github.get_file_content(repo, p)
                if content:
                    files[p] = content[:3000]
        return files
    
    def _format_tree(self, tree: list) -> str:
        """格式化目录树"""
        lines = []
        for item in tree:
            depth = item.get("path", "").count("/")
            indent = "  " * depth
            name = Path(item.get("path", "")).name
            icon = "📁" if item.get("type") == "tree" else "📄"
            lines.append(f"{indent}{icon} {name}")
        return "\n".join(lines)
    
    def _generate_basic(self, repo_info: dict, structure: str, 
                        languages: dict, key_files: dict) -> str:
        """生成基础 README（无 AI 模式）"""
        name = repo_info["name"]
        desc = repo_info.get("description", "") or f"{name} 项目"
        lang = repo_info.get("language", "N/A")
        stars = repo_info.get("stargazers_count", 0)
        lang_pct = ", ".join(
            f"{k} ({round(v/sum(languages.values())*100)}%)" 
            for k, v in sorted(languages.items(), key=lambda x: -x[1])[:3]
        ) if languages else "N/A"
        
        return f"""# {name}

> {desc}

## 📊 项目概览

| 指标 | 值 |
|------|-----|
| 主要语言 | {lang} |
| 语言构成 | {lang_pct} |
| Stars | ⭐ {stars} |

## 📁 目录结构

```
{structure}
```

## 🚀 快速开始

```bash
git clone https://github.com/{repo_info['full_name']}.git
cd {name}
```

## 📄 License

{(repo_info.get('license') or {}).get('name', 'See repository')}
"""
