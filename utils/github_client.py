"""GitHub REST API 客户端"""

import requests
from typing import Optional


class GitHubClient:
    """封装 GitHub API 调用"""
    
    API_BASE = "https://api.github.com"
    
    def __init__(self, token: str = ""):
        self.session = requests.Session()
        self.session.headers["Accept"] = "application/vnd.github.v3+json"
        self.session.headers["User-Agent"] = "MiMo-GitHub-Assistant/1.0"
        if token and token != "YOUR_GITHUB_TOKEN":
            self.session.headers["Authorization"] = f"token {token}"
    
    def get_repo(self, repo: str) -> dict:
        """获取仓库基本信息"""
        resp = self.session.get(f"{self.API_BASE}/repos/{repo}")
        resp.raise_for_status()
        return resp.json()
    
    def get_tree(self, repo: str, sha: str = "HEAD", recursive: bool = True) -> dict:
        """获取仓库目录树"""
        params = {"recursive": "1"} if recursive else {}
        resp = self.session.get(
            f"{self.API_BASE}/repos/{repo}/git/trees/{sha}", params=params
        )
        resp.raise_for_status()
        return resp.json()
    
    def get_file_content(self, repo: str, path: str, ref: str = "HEAD") -> str:
        """获取文件内容"""
        resp = self.session.get(
            f"{self.API_BASE}/repos/{repo}/contents/{path}",
            params={"ref": ref},
            headers={"Accept": "application/vnd.github.v3.raw"},
        )
        if resp.status_code == 404:
            return ""
        resp.raise_for_status()
        return resp.text
    
    def get_issues(self, repo: str, state: str = "open", limit: int = 10) -> list:
        """获取 Issues 列表"""
        resp = self.session.get(
            f"{self.API_BASE}/repos/{repo}/issues",
            params={"state": state, "per_page": limit, "sort": "updated"},
        )
        resp.raise_for_status()
        return [i for i in resp.json() if "pull_request" not in i]
    
    def get_languages(self, repo: str) -> dict:
        """获取仓库语言分布"""
        resp = self.session.get(f"{self.API_BASE}/repos/{repo}/languages")
        resp.raise_for_status()
        return resp.json()
    
    def get_commits(self, repo: str, limit: int = 30) -> list:
        """获取最近提交"""
        resp = self.session.get(
            f"{self.API_BASE}/repos/{repo}/commits",
            params={"per_page": limit},
        )
        resp.raise_for_status()
        return resp.json()
    
    def get_contributors(self, repo: str, limit: int = 10) -> list:
        """获取贡献者列表"""
        resp = self.session.get(
            f"{self.API_BASE}/repos/{repo}/contributors",
            params={"per_page": limit},
        )
        resp.raise_for_status()
        return resp.json()
