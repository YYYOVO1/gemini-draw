# Gemini Draw

通过 Gemini 网页生成图片的 Codex Skill。支持从已有会话取图、核对科研示意图引线、保存复制件，并比较下载文件与网页预览的真实像素。适用于有浏览器控制能力的 Codex 环境。

## 安装

把仓库下载并解压，将含有 SKILL.md、agents 和 scripts 的目录命名为 gemini-draw，放入个人 skills 目录。若设置过 CODEX_HOME，请使用该目录下的 skills。新对话中输入以下示例。

~~~text
$gemini-draw 用 Gemini 画一张白底中文熔池传热示意图，标注热传导和对流方向。
$gemini-draw 从我指定的 Gemini 会话下载已生成的第二张图，保留原文件，不要重新生成。
~~~

需自行登录具备绘图权限的 Gemini 账号。提示词会发送给 Google，可能消耗账户额度。工具不要求提供 API 密钥，也不修改网络设置。

## 全尺寸下载

从目标会话保留一份预览。进入 Gemini 侧栏的 Library → Media，打开相应图片，通过 Go to chat 核对会话与回复，点击 Download full size 并等待文件保存完成。具体操作、超时处理和复制件保存见[浏览器操作说明](scripts/browser.md)。

使用 Python 3.10+ 核验 JPEG、PNG 或 WebP。仅在确认目标图片、官方全尺寸操作和下载事件返回的文件一致后使用 --confirmed-export。

~~~sh
python -m pip install -r requirements.txt
python scripts/verify.py original.jpeg --preview preview.webp --source library --confirmed-export --require-original
python -m unittest discover -s tests -v
~~~

来源可选 library（资料库）、download（会话下载）、copy（复制件）或 preview（预览）。脚本离线运行，输出格式、尺寸、SHA-256 和画面差异。export_attested 记录操作者对下载过程的确认，脚本无法独立鉴定文件来源。

original_verified 还要求来源为资料库或会话下载，两个文件可解码且彼此独立，导出尺寸两轴均不小于预览，宽高比偏差不超过 1%。将图像缩至 128 × 128 后，RGB 平均绝对差须不超过 8，各分区单通道平均差须不超过 32（满值 255）。这些经验阈值用于发现错图，细小标注仍需目视复核。加上 --require-original 后，核验通过返回 0，证据不足或不匹配返回 1，参数或文件读取错误返回 2。

## 实测范围

在 Windows 的 Codex 内置浏览器中，会话下载曾停留在提示阶段。通过资料库成功取得官方全尺寸 JPEG，尺寸为 1344 × 756，与该图的 WebP 预览相同。全尺寸导出不保证增加像素。页面语言、账号权限、浏览器和网络可能影响结果。

此项目独立于 Google，未附带账号信息、会话链接或样图。
