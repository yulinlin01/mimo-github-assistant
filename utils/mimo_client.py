"""MiMo API 客户端 (OpenAI-compatible)"""

import json
import requests
from typing import Optional


class MiMoClient:
    """封装 MiMo API 调用，兼容 OpenAI Chat Completion 接口"""
    
    def __init__(
        self,
        api_key: str,
        api_base: str = "https://api.xiaomimimo.com/v1",
        model: str = "MiMo-V2.5-Pro",
        max_tokens: int = 4096,
        temperature: float = 0.3,
    ):
        self.api_key = api_key
        self.api_base = api_base.rstrip("/")
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.enabled = bool(api_key)
        
        self.session = requests.Session()
        if api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            })
    
    def chat(
        self,
        system_prompt: str,
        user_message: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
    ) -> str:
        """发送对话请求"""
        if not self.enabled:
            return "[MiMo API 未配置，跳过 AI 分析]"
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "max_tokens": max_tokens or self.max_tokens,
            "temperature": temperature if temperature is not None else self.temperature,
        }
        
        try:
            resp = self.session.post(
                f"{self.api_base}/chat/completions",
                json=payload,
                timeout=120,
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]
        except requests.exceptions.RequestException as e:
            return f"[MiMo API 调用失败: {e}]"
        except (KeyError, IndexError) as e:
            return f"[MiMo API 响应解析失败: {e}]"
    
    def analyze_code(self, code: str, question: str) -> str:
        """分析代码片段"""
        system = "你是一个资深软件工程师，擅长代码分析和架构设计。请用中文回答。"
        user = f"## 代码\n```\n{code[:8000]}\n```\n\n## 问题\n{question}"
        return self.chat(system, user)
    
    def analyze_issue(self, title: str, body: str, labels: list) -> str:
        """分析 Issue"""
        system = "你是一个 GitHub Issue 分诊专家。请对 Issue 进行分类、优先级评估，并给出建议。用中文回答。"
        user = f"## Issue\n标题: {title}\n标签: {', '.join(labels)}\n内容:\n{body[:4000]}"
        return self.chat(system, user)
    
    def generate_doc(self, repo_info: dict, structure: str, key_files: dict) -> str:
        """生成项目文档"""
        system = "你是一个技术文档专家。请根据仓库信息生成一份专业的 README.md。用中文回答。"
        user = f"""## 仓库信息
名称: {repo_info.get('name', '')}
描述: {repo_info.get('description', '')}
语言: {repo_info.get('language', '')}
Stars: {repo_info.get('stargazers_count', 0)}

## 目录结构
{structure[:3000]}

## 关键文件内容
{json.dumps({k: v[:2000] for k, v in key_files.items()}, ensure_ascii=False)}
"""
        return self.chat(system, user, max_tokens=8192)
    
    def generate_health_report(self, repo_info: dict, analysis: dict) -> str:
        """生成健康报告"""
        system = "你是一个代码质量评估专家。请从多个维度评估仓库健康度，给出 0-100 的评分和改进建议。用中文回答。"
        user = f"""## 仓库信息
{json.dumps(repo_info, ensure_ascii=False, indent=2)}

## 分析数据
{json.dumps(analysis, ensure_ascii=False, indent=2)}

请生成一份结构化的健康报告，包含：总体评分、各维度评分、优点、改进建议。"""
        return self.chat(system, user, max_tokens=6144)
