from __future__ import annotations

import argparse
import base64
import csv
import json
import mimetypes
import os
import re
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable


# 这个工具的核心原则：默认只预览，真正移动/改名前必须输入 confirm。
PROJECT_FOLDERS = [
    "01_CAD",
    "02_SU模型",
    "03_效果图",
    "04_参考图",
    "05_Prompt提示词",
    "06_汇报文本",
    "07_竞赛排版",
    "08_材质样板",
    "09_施工图",
    "10_归档",
]

IMAGE_CATEGORIES = [
    "外立面",
    "男装店",
    "灯光",
    "材料",
    "平面图",
    "轴测图",
    "节点",
    "竞赛排版",
    "未识别",
]

PROMPT_CATEGORIES = [
    "空间效果图",
    "彩色平面图",
    "竞赛排版",
    "轴测图",
    "材质细节",
    "店铺外立面",
    "未识别",
]

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
VISION_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
PROMPT_EXTS = {".txt", ".md", ".docx"}

IMAGE_KEYWORDS = {
    "外立面": ["外立面", "门头", "店招", "入口", "facade", "front", "entrance", "storefront"],
    "男装店": ["男装", "服装", "成衣", "menswear", "men", "clothing", "apparel", "retail"],
    "灯光": ["灯光", "照明", "灯带", "射灯", "light", "lighting", "led", "spotlight"],
    "材料": ["材料", "材质", "样板", "texture", "material", "wood", "stone", "metal", "fabric"],
    "平面图": ["平面", "平面图", "plan", "floor plan", "layout"],
    "轴测图": ["轴测", "等轴", "axon", "axonometric", "isometric"],
    "节点": ["节点", "大样", "构造", "detail", "section", "node", "joint"],
    "竞赛排版": ["竞赛", "排版", "展板", "版式", "competition", "board", "poster", "presentation"],
}

PROMPT_KEYWORDS = {
    "空间效果图": ["效果图", "空间", "室内", "render", "interior", "perspective"],
    "彩色平面图": ["彩色平面", "平面图", "plan", "floor plan", "colored plan"],
    "竞赛排版": ["竞赛", "排版", "展板", "competition", "board", "poster"],
    "轴测图": ["轴测", "等轴", "axon", "axonometric", "isometric"],
    "材质细节": ["材质", "材料", "细节", "texture", "material", "detail"],
    "店铺外立面": ["外立面", "门头", "facade", "storefront", "front"],
}

AREA_KEYWORDS = {
    "入口区": ["入口", "门头", "外立面", "entrance", "facade", "front"],
    "收银区": ["收银", "cashier", "checkout", "counter"],
    "展示区": ["展示", "陈列", "display", "rack", "shelf"],
    "灯光区": ["灯光", "照明", "light", "lighting"],
    "材料区": ["材料", "材质", "material", "texture"],
    "节点区": ["节点", "大样", "detail", "section"],
}

VIEW_KEYWORDS = {
    "正视角": ["正视", "正面", "front", "elevation"],
    "侧视角": ["侧视", "侧面", "side"],
    "俯视角": ["俯视", "顶视", "top", "overhead"],
    "透视角": ["透视", "perspective", "render", "view"],
    "轴测角": ["轴测", "axon", "isometric"],
}


@dataclass(frozen=True)
class ImageAnalysis:
    source: Path
    category: str
    tags: list[str]
    summary: str
    confidence: float
    method: str
    reason: str
    thumbnail: Path | None = None


@dataclass(frozen=True)
class MovePlan:
    source: Path
    destination: Path
    action: str
    category: str
    tags: list[str]
    reason: str


@dataclass(frozen=True)
class RenamePlan:
    source: Path
    destination: Path
    area: str
    view: str
    sequence: int
    tags: list[str]
    reason: str


@dataclass(frozen=True)
class PromptPlan:
    source: Path
    destination: Path
    category: str
    reason: str


def normalize_text(value: str) -> str:
    return value.lower().replace("_", " ").replace("-", " ")


def sanitize_filename(value: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*]+', "_", value).strip()
    return cleaned or "未命名"


def classify_by_keywords(text: str, keyword_map: dict[str, list[str]], default: str = "未识别") -> tuple[str, str]:
    normalized = normalize_text(text)
    for category, keywords in keyword_map.items():
        for keyword in keywords:
            if keyword.lower() in normalized:
                return category, f"文件名命中关键词：{keyword}"
    return default, "未命中文件名关键词"


def unique_destination(path: Path, reserved: set[Path]) -> Path:
    candidate = path
    while candidate.exists() or candidate in reserved:
        candidate = candidate.with_name(f"{candidate.stem}_copy{candidate.suffix}")
    reserved.add(candidate)
    return candidate


def iter_files(source_dir: Path, project_root: Path) -> Iterable[Path]:
    for path in source_dir.rglob("*"):
        if not path.is_file():
            continue
        try:
            path.relative_to(project_root)
            continue
        except ValueError:
            yield path


def is_effect_image(path: Path) -> bool:
    text = normalize_text(" ".join(path.parts))
    keywords = ["效果图", "render", "渲染", "透视", "perspective", "final", "出图"]
    return any(keyword in text for keyword in keywords)


def detect_area_and_view(path: Path, analysis: ImageAnalysis | None = None) -> tuple[str, str]:
    text = path.stem
    if analysis:
        text = f"{text} {' '.join(analysis.tags)} {analysis.summary}"
    area, _ = classify_by_keywords(text, AREA_KEYWORDS, "未识别区域")
    view, _ = classify_by_keywords(text, VIEW_KEYWORDS, "透视角")
    return area, view


def encode_image_as_data_url(path: Path) -> str:
    mime_type = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    raw = path.read_bytes()
    return f"data:{mime_type};base64,{base64.b64encode(raw).decode('ascii')}"


def analyze_image_with_openai(path: Path, model: str, detail: str) -> ImageAnalysis:
    """调用 OpenAI Vision。失败时抛出异常，外层会回退到文件名分类。"""
    from openai import OpenAI

    client = OpenAI()
    prompt = (
        "你是室内设计资料整理助手。请识别这张图片，并只返回 JSON。"
        "category 必须从以下分类中选择一个：外立面、男装店、灯光、材料、平面图、轴测图、节点、竞赛排版、未识别。"
        "tags 返回 3 到 8 个中文短标签。summary 用一句中文说明图片内容。"
        "confidence 返回 0 到 1 的小数。"
        '格式：{"category":"外立面","tags":["门头","玻璃","夜景"],"summary":"...","confidence":0.8}'
    )
    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": prompt},
                    {"type": "input_image", "image_url": encode_image_as_data_url(path), "detail": detail},
                ],
            }
        ],
    )
    raw_text = response.output_text.strip()
    data = json.loads(raw_text[raw_text.find("{") : raw_text.rfind("}") + 1])
    category = data.get("category", "未识别")
    if category not in IMAGE_CATEGORIES:
        category = "未识别"
    tags = [str(item).strip() for item in data.get("tags", []) if str(item).strip()][:8]
    return ImageAnalysis(
        source=path,
        category=category,
        tags=tags,
        summary=str(data.get("summary", "")).strip(),
        confidence=float(data.get("confidence", 0) or 0),
        method="openai_vision",
        reason="OpenAI Vision 自动识别",
    )


def analyze_image_by_filename(path: Path) -> ImageAnalysis:
    category, reason = classify_by_keywords(path.stem, IMAGE_KEYWORDS)
    tags = [category] if category != "未识别" else []
    return ImageAnalysis(
        source=path,
        category=category,
        tags=tags,
        summary=f"根据文件名初步判断为：{category}",
        confidence=0.35 if category != "未识别" else 0.1,
        method="filename_keywords",
        reason=reason,
    )


def create_thumbnail(source: Path, thumbnail_dir: Path, size: int) -> Path | None:
    """生成缩略图。Pillow 不支持或图片损坏时，不阻断主流程。"""
    try:
        from PIL import Image
    except ImportError:
        return None

    try:
        thumbnail_dir.mkdir(parents=True, exist_ok=True)
        target = thumbnail_dir / f"{sanitize_filename(source.stem)}.jpg"
        with Image.open(source) as image:
            image.thumbnail((size, size))
            image.convert("RGB").save(target, "JPEG", quality=85)
        return target
    except Exception:
        return None


def analyze_images(source_dir: Path, project_root: Path, vision: str, model: str, detail: str, thumbnail_size: int) -> list[ImageAnalysis]:
    analyses: list[ImageAnalysis] = []
    thumbnail_dir = project_root / "_preview" / "thumbnails"
    for path in sorted(iter_files(source_dir, project_root), key=lambda item: str(item).lower()):
        if path.suffix.lower() not in IMAGE_EXTS:
            continue
        thumbnail = create_thumbnail(path, thumbnail_dir, thumbnail_size)
        analysis: ImageAnalysis
        if vision == "openai" and path.suffix.lower() in VISION_EXTS:
            try:
                analysis = analyze_image_with_openai(path, model, detail)
            except Exception as exc:
                fallback = analyze_image_by_filename(path)
                analysis = ImageAnalysis(
                    source=path,
                    category=fallback.category,
                    tags=fallback.tags,
                    summary=fallback.summary,
                    confidence=fallback.confidence,
                    method="filename_keywords",
                    reason=f"OpenAI Vision 失败，已回退：{exc}",
                )
        else:
            analysis = analyze_image_by_filename(path)
        analyses.append(
            ImageAnalysis(
                source=analysis.source,
                category=analysis.category,
                tags=analysis.tags,
                summary=analysis.summary,
                confidence=analysis.confidence,
                method=analysis.method,
                reason=analysis.reason,
                thumbnail=thumbnail,
            )
        )
    return analyses


def read_prompt_text(path: Path) -> str:
    if path.suffix.lower() in {".txt", ".md"}:
        for encoding in ("utf-8-sig", "utf-8", "gbk"):
            try:
                return path.read_text(encoding=encoding)
            except UnicodeDecodeError:
                continue
        return path.read_text(errors="ignore")

    if path.suffix.lower() == ".docx":
        try:
            from docx import Document
        except ImportError as exc:
            raise RuntimeError("读取 docx 需要安装 python-docx：pip install -r requirements.txt") from exc
        document = Document(str(path))
        return "\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())
    return ""


def build_project_dirs(project_root: Path) -> list[Path]:
    dirs = [project_root]
    dirs.extend(project_root / folder for folder in PROJECT_FOLDERS)
    dirs.extend(project_root / "04_参考图" / category for category in IMAGE_CATEGORIES)
    dirs.extend(project_root / "05_Prompt提示词" / category for category in PROMPT_CATEGORIES)
    return dirs


def build_move_preview(project_root: Path, analyses: list[ImageAnalysis]) -> list[MovePlan]:
    reserved: set[Path] = set()
    plans: list[MovePlan] = []
    for analysis in analyses:
        if is_effect_image(analysis.source):
            continue
        destination = unique_destination(project_root / "04_参考图" / analysis.category / analysis.source.name, reserved)
        plans.append(MovePlan(analysis.source, destination, "move_reference_image", analysis.category, analysis.tags, analysis.reason))
    return plans


def build_rename_preview(project_root: Path, project_name: str, date_text: str, analyses: list[ImageAnalysis]) -> list[RenamePlan]:
    reserved: set[Path] = set()
    plans: list[RenamePlan] = []
    effect_analyses = [analysis for analysis in analyses if is_effect_image(analysis.source)]
    for index, analysis in enumerate(effect_analyses, start=1):
        area, view = detect_area_and_view(analysis.source, analysis)
        filename = f"{sanitize_filename(project_name)}_{area}_{view}_{index:02d}_{date_text}{analysis.source.suffix.lower()}"
        destination = unique_destination(project_root / "03_效果图" / filename, reserved)
        plans.append(RenamePlan(analysis.source, destination, area, view, index, analysis.tags, analysis.reason))
    return plans


def build_prompt_preview(source_dir: Path, project_root: Path) -> list[PromptPlan]:
    reserved: set[Path] = set()
    plans: list[PromptPlan] = []
    for path in iter_files(source_dir, project_root):
        if path.suffix.lower() not in PROMPT_EXTS:
            continue
        category, reason = classify_by_keywords(f"{path.stem} {path.parent.name}", PROMPT_KEYWORDS)
        destination = unique_destination(project_root / "05_Prompt提示词" / category / f"{sanitize_filename(path.stem)}.txt", reserved)
        plans.append(PromptPlan(path, destination, category, reason))
    return plans


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        if not rows:
            file.write("")
            return
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_previews(
    project_root: Path,
    dirs: list[Path],
    analyses: list[ImageAnalysis],
    moves: list[MovePlan],
    renames: list[RenamePlan],
    prompts: list[PromptPlan],
) -> None:
    preview_dir = project_root / "_preview"
    write_csv(preview_dir / "folder_preview.csv", [{"action": "create_folder", "path": str(path)} for path in dirs if not path.exists()])
    write_csv(
        preview_dir / "image_analysis_preview.csv",
        [
            {
                "source": str(item.source),
                "category": item.category,
                "tags": "、".join(item.tags),
                "summary": item.summary,
                "confidence": f"{item.confidence:.2f}",
                "method": item.method,
                "thumbnail": str(item.thumbnail or ""),
                "reason": item.reason,
            }
            for item in analyses
        ],
    )
    write_csv(
        preview_dir / "move_preview.csv",
        [
            {
                "action": item.action,
                "category": item.category,
                "tags": "、".join(item.tags),
                "source": str(item.source),
                "destination": str(item.destination),
                "reason": item.reason,
            }
            for item in moves
        ],
    )
    write_csv(
        preview_dir / "rename_preview.csv",
        [
            {
                "action": "rename_effect_image",
                "area": item.area,
                "view": item.view,
                "sequence": f"{item.sequence:02d}",
                "tags": "、".join(item.tags),
                "source": str(item.source),
                "destination": str(item.destination),
                "reason": item.reason,
            }
            for item in renames
        ],
    )
    write_csv(
        preview_dir / "prompt_preview.csv",
        [
            {
                "action": "extract_prompt_copy",
                "category": item.category,
                "source": str(item.source),
                "destination": str(item.destination),
                "reason": item.reason,
            }
            for item in prompts
        ],
    )
    (preview_dir / "image_analysis_preview.json").write_text(
        json.dumps(
            [
                {
                    "source": str(item.source),
                    "filename": item.source.name,
                    "category": item.category,
                    "tags": item.tags,
                    "summary": item.summary,
                    "confidence": item.confidence,
                    "method": item.method,
                    "thumbnail": str(item.thumbnail or ""),
                    "reason": item.reason,
                }
                for item in analyses
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def execute_plan(dirs: list[Path], moves: list[MovePlan], renames: list[RenamePlan], prompts: list[PromptPlan]) -> None:
    for folder in dirs:
        folder.mkdir(parents=True, exist_ok=True)
    for item in moves:
        item.destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(item.source), str(item.destination))
    for item in renames:
        item.destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(item.source), str(item.destination))
    for item in prompts:
        item.destination.parent.mkdir(parents=True, exist_ok=True)
        content = read_prompt_text(item.source)
        item.destination.write_text(f"来源文件：{item.source}\n分类：{item.category}\n\n{content}", encoding="utf-8")


def ask_confirm() -> bool:
    answer = input("预览已生成。确认执行移动/重命名/创建整理文件吗？请输入 confirm：").strip()
    return answer == "confirm"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="空间设计文件整理助手：支持 OpenAI Vision、标签、缩略图和安全预览。")
    parser.add_argument("--project-name", "-p", help="项目名称，例如：九道木男装店")
    parser.add_argument("--source", "-s", help="要整理的源文件夹路径")
    parser.add_argument("--output", "-o", help="项目文件夹创建位置。默认在源文件夹旁边创建。")
    parser.add_argument("--date", help="效果图文件名日期，格式 YYYYMMDD。默认使用今天。")
    parser.add_argument("--vision", choices=["off", "openai"], default="off", help="图片识别方式。off=只用文件名；openai=调用 OpenAI Vision。")
    parser.add_argument("--model", default="gpt-4.1-mini", help="OpenAI Vision 使用的模型。")
    parser.add_argument("--detail", choices=["low", "high", "auto"], default="low", help="OpenAI Vision 图片细节级别。low 更省。")
    parser.add_argument("--thumbnail-size", type=int, default=360, help="缩略图最大边长。")
    parser.add_argument("--execute", action="store_true", help="生成预览后进入确认执行流程。仍然必须输入 confirm。")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    project_name = args.project_name or input("请输入项目名称：").strip()
    source_text = args.source or input("请输入要整理的源文件夹路径：").strip().strip('"')
    if not project_name:
        raise SystemExit("项目名称不能为空。")

    source_dir = Path(source_text).expanduser().resolve()
    if not source_dir.exists() or not source_dir.is_dir():
        raise SystemExit(f"源文件夹不存在或不是文件夹：{source_dir}")
    if args.vision == "openai" and not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("使用 --vision openai 前，请先设置环境变量 OPENAI_API_KEY。")

    output_base = Path(args.output).expanduser().resolve() if args.output else source_dir.parent
    project_root = output_base / sanitize_filename(project_name)
    date_text = args.date or datetime.now().strftime("%Y%m%d")
    if not re.fullmatch(r"\d{8}", date_text):
        raise SystemExit("日期格式必须是 YYYYMMDD，例如 20260506。")

    (project_root / "_preview").mkdir(parents=True, exist_ok=True)
    dirs = build_project_dirs(project_root)
    analyses = analyze_images(source_dir, project_root, args.vision, args.model, args.detail, args.thumbnail_size)
    moves = build_move_preview(project_root, analyses)
    renames = build_rename_preview(project_root, project_name, date_text, analyses)
    prompts = build_prompt_preview(source_dir, project_root)
    write_previews(project_root, dirs, analyses, moves, renames, prompts)

    print("\n预览已生成，尚未移动、重命名或覆盖任何原文件。")
    print(f"项目文件夹：{project_root}")
    print(f"预览清单：{project_root / '_preview'}")
    print(f"图片识别：{len(analyses)}")
    print(f"参考图移动预览：{len(moves)}")
    print(f"效果图重命名预览：{len(renames)}")
    print(f"Prompt 整理预览：{len(prompts)}")

    if args.execute:
        if ask_confirm():
            execute_plan(dirs, moves, renames, prompts)
            print("已执行完成。没有删除任何文件；同名目标已按 _copy 规则避让。")
        else:
            print("未输入 confirm，已取消执行。")
    else:
        print("\n当前是预览模式。检查 CSV/JSON 后，加 --execute 重新运行，并输入 confirm。")


if __name__ == "__main__":
    main()
