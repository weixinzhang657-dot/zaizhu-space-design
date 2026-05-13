# 空间设计文件整理助手

这是一个安全版空间设计资料整理工具，包含两部分：

- Python 命令行工具：生成项目目录、图片识别、标签、缩略图、CSV/JSON 预览，确认后才执行移动和重命名。
- 深色网页看板：拖入图片后生成缩略图，可以拖拽调整分类，并导出移动预览 CSV。

## 安全规则

- 默认只预览，不移动、不重命名、不覆盖原文件。
- 执行前必须加 `--execute`，并手动输入 `confirm`。
- 遇到同名目标文件自动追加 `_copy`。
- 永远不会删除文件。
- OpenAI Vision 是可选项，不配置 API Key 时仍可用文件名关键词分类。

## 图片分类

图片会被分到：

- 外立面
- 男装店
- 灯光
- 材料
- 平面图
- 轴测图
- 节点
- 竞赛排版
- 未识别

## 1. 安装命令

进入 Python 工具目录：

```powershell
cd "C:\Users\Administrator\Documents\New project\spatial_design_file_assistant"
```

创建虚拟环境：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

安装依赖：

```powershell
pip install -r requirements.txt
```

依赖说明：

- `openai`：调用 OpenAI Vision。
- `pillow`：生成缩略图。
- `python-docx`：读取 `.docx` prompt。

## 2. 运行命令

交互式运行：

```powershell
python space_design_assistant.py
```

直接指定参数：

```powershell
python space_design_assistant.py --project-name "九道木男装店" --source "D:\设计资料\九道木原始资料"
```

## 3. 怎么指定要整理的文件夹

用 `--source` 指定源文件夹：

```powershell
python space_design_assistant.py --project-name "九道木男装店" --source "D:\设计资料\九道木原始资料"
```

默认会在源文件夹旁边创建项目文件夹。也可以用 `--output` 指定输出位置：

```powershell
python space_design_assistant.py --project-name "九道木男装店" --source "D:\设计资料\九道木原始资料" --output "D:\整理后项目"
```

## 4. 怎么先预览

默认就是预览模式：

```powershell
python space_design_assistant.py --project-name "九道木男装店" --source "D:\设计资料\九道木原始资料"
```

会生成：

```text
_preview\folder_preview.csv
_preview\image_analysis_preview.csv
_preview\image_analysis_preview.json
_preview\move_preview.csv
_preview\rename_preview.csv
_preview\prompt_preview.csv
_preview\thumbnails\
```

这些文件用于检查分类、标签、缩略图、移动目标和重命名目标。

## 5. 使用 OpenAI Vision 自动识别图片

先设置 API Key：

```powershell
$env:OPENAI_API_KEY="你的 OpenAI API Key"
```

运行：

```powershell
python space_design_assistant.py --project-name "九道木男装店" --source "D:\设计资料\九道木原始资料" --vision openai
```

默认使用：

```text
gpt-4.1-mini
```

为了省成本，默认图片细节是 `low`。如果你希望识别更多细节：

```powershell
python space_design_assistant.py --project-name "九道木男装店" --source "D:\设计资料\九道木原始资料" --vision openai --detail high
```

如果 OpenAI Vision 调用失败，程序会自动回退到文件名关键词分类，并把原因写进预览 CSV。

## 6. 怎么确认执行

检查 `_preview` 里的 CSV / JSON 没问题后，再加 `--execute`：

```powershell
python space_design_assistant.py --project-name "九道木男装店" --source "D:\设计资料\九道木原始资料" --vision openai --execute
```

程序会提示：

```text
预览已生成。确认执行移动/重命名/创建整理文件吗？请输入 confirm：
```

只有输入：

```text
confirm
```

才会真正执行。

## 7. 使用深色拖拽 UI

回到项目根目录：

```powershell
cd "C:\Users\Administrator\Documents\New project"
```

安装前端依赖：

```powershell
npm install
```

启动 UI：

```powershell
npm run dev
```

浏览器打开终端显示的地址，通常是：

```text
http://localhost:5173
```

用法：

1. 点击“添加图片”，或把图片拖到页面里。
2. 页面会生成缩略图，并按文件名关键词初步分类。
3. 把图片卡片拖到对应分类列。
4. 可以手动编辑标签。
5. 点击“导出 CSV”生成移动预览清单。
6. 点击“导出 JSON”保存当前看板状态。

注意：网页看板只负责预览和导出清单，不会直接改动本地文件。

## OpenAI Vision 说明

OpenAI 官方文档说明，Responses API 支持图片输入，可以用图片 URL 或 base64 data URL 传入图片；`detail` 可设为 `low`、`high` 或 `auto`。本工具使用 base64 data URL，并默认 `detail=low` 以减少成本。

