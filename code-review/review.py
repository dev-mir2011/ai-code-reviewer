from google import genai
from dotenv import load_dotenv
import os
import json
import ast
import sys


def resource_path(relative_path: str) -> str:
    """Get absolute path to resource, works in dev and PyInstaller exe"""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)


def get_API_KEY():
    load_dotenv()
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found in .env")
    return GEMINI_API_KEY


review_system_prompt_path = resource_path(r"prompts\review.txt")

with open(review_system_prompt_path) as file:
    REVIEW_SYSTEM_PROMPT = file.read()


def extract_json_safe(text: str) -> dict:
    """
    Extract JSON object from Gemini response safely.
    Handles multi-line JSON and stray text outside braces.
    """
    if not text or not text.strip():
        raise ValueError("Empty response from Gemini")

    # Remove possible code fences
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]
        text = "\n".join(lines)

    # Try to find JSON from first '{' to last '}'
    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end == -1:
        raise ValueError(f"No JSON found in response:\n{text}")

    json_str = text[start:end]

    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        # Attempt to fix common issues: replace unescaped newlines
        cleaned = json_str.replace("\n", "\\n").replace("\r", "")
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            raise ValueError(f"Invalid JSON:\n{json_str}")


def format_code(code: str, lang: str):
    code = f"This is the code in {lang.strip().capitalize()}, {code}."
    return code


def getReviewFromGemini(code: str, lang: str, mode: str, input_type="source_code"):
    client = genai.Client(api_key=get_API_KEY())
    try:
        ast.parse(code)
        syntax_ok = True
    except SyntaxError as e:
        syntax_ok = False

    payload = {
        "mode": mode,
        "language": lang,
        "input_type": input_type,
        "requirements": [
            "validate syntax first",
            "report syntax errors before runtime errors",
            "do not assume code executes successfully",
        ],
        "syntax": syntax_ok,
        "code": code,
    }

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[
            {
                "role": "user",
                "parts": [
                    {"text": REVIEW_SYSTEM_PROMPT + "\n\n" + json.dumps(payload)}
                ],
            }
        ],
    )

    return extract_json_safe(response.text)


def json_to_markdown(data: dict) -> str:
    md = []

    if "analysis_stage" in data:
        md.append("## Analysis Stage")
        md.append(f"**{data['analysis_stage']}**\n")

    def render_list(title, items, formatter):
        if not items:
            return
        md.append(f"## {title}")
        for item in items:
            if isinstance(item, dict):
                md.append(formatter(item))
            else:
                # item is a string or other primitive
                md.append(f"- {item}")
        md.append("")

    render_list(
        "Errors",
        data.get("errors", []),
        lambda e: f"- **Line {e.get('line', '?')}**: {e.get('message', '')}",
    )

    render_list(
        "Issues",
        data.get("issues", []),
        lambda i: f"- {i.get('message') or i.get('description', '')}",
    )

    if data.get("fixes"):
        md.append("## Fixes")
        for f in data["fixes"]:
            if not isinstance(f, dict):
                md.append(f"- {f}")
                continue
            md.append(f"- **Line {f.get('line', '?')}**")
            if "replacement" in f:
                md.append("```")
                md.append(f["replacement"])
                md.append("```")
        md.append("")

    render_list(
        "Explanations",
        data.get("explanations", []),
        lambda e: f"- {e.get('explanation') or e.get('reason', '')}",
    )

    render_list(
        "Suggestions",
        data.get("suggestions", []),
        lambda s: f"- {s.get('description', s.get('message', ''))}",
    )

    render_list(
        "Recommendations",
        data.get("recommendations", []),
        lambda r: f"- {r.get('advice') if isinstance(r, dict) else r}",
    )

    return "\n".join(md)


if __name__ == "__main__":
    with open(r"code-review\test.py") as py:
        code = py.read()

    output = getReviewFromGemini(code, "python", "review", input_type="source_code")
    print(output)
    with open(r"code-review\output.json", "w") as f:
        json.dump(output, f, indent=4)
