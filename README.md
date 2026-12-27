# Gemini Draw

通过 Gemini 网页生成图片的 Codex Skill。支持从已有会话取图、核对科研示意图引线、保存复制件，并比较下载文件与网页预览的真实像素。适用于有浏览器控制能力的 Codex 环境。

## 安装

把仓库下载并解压，将含有 SKILL.md、agents 和 scripts 的目录命名为 gemini-draw，放入个人 skills 目录。若设置过 CODEX_HOME，请使用该目录下的 skills。新对话中输入以下示例。

~~~text
$gemini-draw 用 Gemini 画一张白底中文熔池传热示意图，标注热传导和对流方向。
$gemini-draw 从我指定的 Gemini 会话下载已生成的第二张图，保留原文件，不要重新生成。
~~~

需自行登录具备绘图权限的 Gemini 账号。提示词会发送给 Google，可能消耗账户额度。工具不要求提供 API 密钥，也不修改网络设置。

## 下载质量

1. 首选 Gemini 自带的全尺寸下载，检查文件是否真实落盘。
2. 浏览器下载失败时，在图片菜单选择复制。打开 [本地保存页](scripts/save.html)，按 Ctrl+V 或 Command+V，核对画面并保存。页面不向服务器发送图片。复制件可能仅有预览分辨率。
3. 可选的 Python 脚本可独立核验 PNG、JPEG、WebP。建议在独立环境运行。

~~~sh
python -m pip install -r requirements.txt
python scripts/verify.py candidate.png --preview preview.webp --source download
python -m unittest discover -s tests
~~~

脚本返回实际格式、像素尺寸、SHA-256 和缩略图差异。original_verified 固定为 false，表示仅凭像素无法证明来源。来源还须通过网页导出过程确认。两张图即使缩略图一致也可能在细节上有差异。

## 验证范围

已在 Windows 的 Codex 内置浏览器验证 Gemini 生成、预览保存、图片菜单复制和本地 PNG 保存。一次实测中预览与复制件均为 1344 × 756，官方全尺寸下载未返回文件。页面语言、账号权限、浏览器和网络都可能影响结果。详见 [操作与排错](scripts/browser.md)。

此项目独立于 Google，未附带账号信息、会话链接或样图。
