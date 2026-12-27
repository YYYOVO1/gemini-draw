# Gemini Draw

**简体中文** · [English](README.en.md)

在 Codex 里用 [Gemini 网页版](https://gemini.google.com/app) 画图、修改图片，或从已有对话取回原图。适合需要核对中文标注、引线位置和实际像素的科研插图，也可以用于普通图片。

**开始前**，确认 Codex 能操作浏览器，并在同一个浏览器中登录有绘图权限的 Gemini 账号。无需 Gemini API 密钥。生成和修改可能消耗账号额度，提示词和你指定上传的文件会发送给 Google。

## 安装

下面三种方式任选一种。已有安装时请直接更新，避免同名技能出现两次。

### 方式一 · 让 Codex 安装

把下面这句话发到 Codex 对话框。仓库根目录就是技能目录。

```text
$skill-installer 请从 https://github.com/YYYOVO1/gemini-draw 安装技能，使用仓库根目录（--path .），安装名为 gemini-draw（--name gemini-draw）。
```

### 方式二 · 用 Git 安装

在 Windows PowerShell、macOS 或 Linux 终端执行以下命令，安装到当前用户的[个人技能目录](https://developers.openai.com/codex/skills/)。

```sh
git clone https://github.com/YYYOVO1/gemini-draw.git "$HOME/.agents/skills/gemini-draw"
```

之后可用 `git -C "$HOME/.agents/skills/gemini-draw" pull --ff-only` 更新。

### 方式三 · 手动安装 ZIP

1. [下载 ZIP](https://github.com/YYYOVO1/gemini-draw/archive/refs/heads/main.zip) 并解压，把包含 `SKILL.md` 的文件夹从 `gemini-draw-main` 改名为 `gemini-draw`。
2. 将整个文件夹放到 Windows 的 `%USERPROFILE%\.agents\skills\` 或 macOS / Linux 的 `~/.agents/skills/`。目录不存在时先创建。
3. 检查路径末尾是 `gemini-draw/SKILL.md`，中间不要多套一层目录。更新时先备份本地修改，再用新版文件夹替换旧版。

## 第一次使用

在 Codex 新对话中输入 `$`，选择 `gemini-draw`，或直接粘贴下面的请求。若技能没有出现，重启 Codex 再试。部分安装器会使用 `$CODEX_HOME/skills`（默认 `~/.codex/skills`），排查时请检查安装器返回的实际路径。

```text
$gemini-draw 用 Gemini 画一张 16:9 白底中文电弧增材制造（WAAM）原理图。
焊枪向右移动，已凝固的焊道在左侧。“焊丝”引线要落在导电嘴下方露出的细丝上。
下载全尺寸原图到当前项目的 outputs 文件夹，告诉我实际格式、宽高和文件路径。
```

完成后打开输出文件，核对文字、箭头和引线。像素检查无法判断科研内容是否正确。

### 修改已有图片

```text
$gemini-draw 将我这次附上的图片上传到 Gemini，把背景改为纯白。
保留中文标注和原构图，将修改版另存到 outputs，不覆盖原文件。
```

### 只下载，不重新生成

将占位符替换为你有权访问的 Gemini 对话链接。若有多张相似图片，请同时描述位置和画面特征。

```text
$gemini-draw 打开 <Gemini 对话链接>，只下载第二张带蓝色箭头的图。
保留原始文件，比较预览和原图尺寸。若无法取得原图，请说明原因，不要重新生成。
```

## 如何判断是否拿到了原图

技能优先从 **资料库 → 媒体** 打开图片，通过 **前往聊天** 核对回复，再点击 **下载完整尺寸**（Download full size）。如果资料库尚未同步，会尝试从原对话下载。

| 遇到的情况 | 怎么处理 |
| --- | --- |
| 提示正在下载，却找不到文件 | 查看浏览器下载记录，等文件保存完成。仅有提示无法证明下载成功。 |
| 明确要求 2K，文件仍为 1344 × 756 | 全尺寸指 Gemini 提供的导出版本。实测中，指定 2560 × 1440 后，JPEG 导出与 WebP 预览仍都是 1344 × 756。请以实际像素为准。 |
| 只能复制图片 | 在 Gemini 复制图片，用浏览器打开安装目录中的 [scripts/save.html](scripts/save.html)，按 Ctrl+V 或 Command+V 保存。页面仅在本地处理图片，结果应标为复制件。 |
| 无法访问 Gemini、要求登录或出现 1060 | 在 Codex 使用的浏览器里打开 Gemini，完成登录或验证，检查账号权限和页面提示。不要把密码、Cookie 或验证码发给技能。 |

更多下载步骤见[浏览器操作说明](scripts/browser.md)。

## 可选 · 在本地核验文件

浏览器绘图和下载可以单独使用。运行 [verify.py](scripts/verify.py) 需要 Python 3.10+ 和 Pillow。在含有 `SKILL.md` 的目录打开终端。将示例文件名换成实际路径。

建议使用独立环境。如果还没有，在 Windows PowerShell 中运行 `py -m venv .venv`，再运行 `.\.venv\Scripts\Activate.ps1`。在 macOS 或 Linux 中运行 `python3 -m venv .venv`，再运行 `source .venv/bin/activate`。

```sh
python -m pip install -r requirements.txt
python scripts/verify.py "preview.webp" --source preview
```

只有亲自或通过浏览器工具确认**目标回复、全尺寸下载操作和保存的文件**相互对应时，才使用 `--confirmed-export`。预览与下载文件需分别保存。

```sh
python scripts/verify.py "original.jpeg" --preview "preview.webp" --source library --confirmed-export --require-original
```

- `--source` 可选 `library`（资料库）、`download`（会话下载）、`copy`（复制件）或 `preview`（预览）。后两种不能通过原图核验。
- JSON 结果包含格式、宽高、SHA-256 和画面差异。`export_attested` 记录调用者对下载过程的确认，脚本无法独立鉴定来源。
- `original_verified` 为真还要求两份文件独立且可解码，导出宽高都不小于预览，画面匹配。使用 `--require-original` 时，退出码 `0` 表示通过，`1` 表示证据不足或不匹配，`2` 表示参数或文件错误。

<details>
<summary>画面匹配规则与测试命令</summary>

宽高比相对偏差不得超过 1%。两图缩至 128 × 128 后，RGB 平均绝对差不得超过 8，分成 8 × 8 个区域后，任一区域单通道平均差不得超过 32（满值 255）。这些阈值用于筛查错图，细节仍需目视检查。

```sh
python -m unittest discover -s tests -v
```

</details>

本项目独立于 Google。请勿在公开 Issue 中粘贴私人对话链接、登录信息或未公开的研究数据。
