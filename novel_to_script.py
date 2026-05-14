"""
小说转短剧脚本工具
调用智谱 AI GLM-4-Flash 模型，将小说片段转换为短剧脚本 JSON 格式
"""

import json
import requests


def novel_to_script(novel_text: str, api_key: str) -> dict:
    """
    将小说文本转换为短剧脚本

    Args:
        novel_text: 小说文本（约500字）
        api_key: 智谱 AI API Key

    Returns:
        解析后的短剧脚本 JSON 对象
    """
    prompt = f"""你是一个专业的短剧脚本编剧。请将以下小说片段（约500字）拆解为短剧脚本，严格按 JSON 数组格式输出，每个场景包含：
- scene_id: 场景序号
- location: 地点
- characters: 出场角色列表
- action: 角色动作描述
- lines: 对话内容，格式 "角色名: 台词"

要求：
1. 保留核心剧情冲突和情感转折。
2. 每个场景动作简洁，台词口语化。
3. 输出只包含 JSON，不要有其他解释。

小说内容：
\"\"\"
{novel_text}
\"\"\"
"""

    response = requests.post(
        url="https://open.bigmodel.cn/api/paas/v4/chat/completions",
        headers={
            "Content-Type": "application/json",
            "Authorization": api_key
        },
        json={
            "model": "glm-4-flash",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        },
        timeout=60
    )

    response.raise_for_status()
    result = response.json()

    content = result["choices"][0]["message"]["content"]

    # 尝试提取 JSON 内容
    content = content.strip()
    if content.startswith("```json"):
        content = content[7:]
    if content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    return json.loads(content)


def main():
    """主函数：交互式输入小说文本并输出短剧脚本"""
    print("=" * 50)
    print("小说转短剧脚本工具")
    print("=" * 50)

    # 获取 API Key
    api_key = input("请输入智谱 AI API Key: ").strip()
    if not api_key:
        print("错误：API Key 不能为空")
        return

    print("\n请输入小说文本（输入空行结束）：")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)

    novel_text = "\n".join(lines)

    if not novel_text.strip():
        print("错误：小说文本不能为空")
        return

    print("\n正在生成短剧脚本...\n")

    try:
        script = novel_to_script(novel_text, api_key)
        print(json.dumps(script, ensure_ascii=False, indent=2))
    except requests.exceptions.RequestException as e:
        print(f"API 请求错误: {e}")
    except json.JSONDecodeError as e:
        print(f"JSON 解析错误: {e}")
    except Exception as e:
        print(f"发生错误: {e}")


if __name__ == "__main__":
    main()