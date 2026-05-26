import json
import os
from pathlib import Path
from typing import TypedDict

from openai import OpenAI


class ClassifyResult(TypedDict):
    app_categories: dict[str, list[str]]
    project_files: dict[str, list[str]]


def classify_files(
    shortcuts: list[Path],
    files: list[Path],
    project_keywords: dict[str, list[str]],
    app_categories: dict[str, list[str]],
    api_key: str | None = None,
) -> ClassifyResult:
    client = OpenAI(
        api_key=api_key or os.environ.get("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
    )

    shortcut_names = [p.name for p in shortcuts]
    file_names = [p.name for p in files]

    prompt = f"""你是桌面文件整理助手。请根据文件名分类以下文件。

App 分类规则（关键词→分类文件夹）：
{json.dumps(app_categories, ensure_ascii=False, indent=2)}

项目关键词规则（关键词→项目名）：
{json.dumps(project_keywords, ensure_ascii=False, indent=2)}

快捷方式文件（.lnk/.url）：
{json.dumps(shortcut_names, ensure_ascii=False)}

普通文件：
{json.dumps(file_names, ensure_ascii=False)}

规则：
- 快捷方式按 App 分类规则归类，无法匹配的放"其他应用"
- 普通文件按项目关键词规则归类，文件名含中文但无法匹配项目的归"工作项目\\其他项目"，无意义文件名归"临时未分类"，个人图片/视频/压缩包归"个人文件"

严格按以下 JSON 格式输出，不要任何解释：
{{
  "app_categories": {{
    "游戏": [],
    "工作工具": [],
    "社交通讯": [],
    "系统工具": [],
    "其他应用": []
  }},
  "project_files": {{
    "项目名或个人文件或临时未分类": []
  }}
}}"""

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
        )
    except Exception as e:
        raise RuntimeError(f"AI 分类失败: {e}") from e

    if not response.choices or not response.choices[0].message.content:
        raise RuntimeError("AI 分类失败: 模型响应不包含文本内容")

    try:
        result = json.loads(response.choices[0].message.content)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"AI 分类失败: 模型返回无效 JSON — {e}") from e

    required_keys = {"app_categories", "project_files"}
    if not isinstance(result, dict) or not required_keys.issubset(result.keys()):
        raise RuntimeError(f"AI 分类失败: 响应缺少必需字段 {required_keys}")

    return result
