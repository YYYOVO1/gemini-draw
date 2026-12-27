# 浏览器下载与排错

先记录目标 Gemini 会话地址和目标回复的预览。打开同一账号侧栏的 Library，等待 Media 区域加载，按缩略图找到目标，打开预览。若只有 Untitled，结合图片内容、文字和 Go to chat 核对。链接带回复片段时优先匹配具体回复。若源地址没有片段且同一会话含多个相似结果，先打开链接确认回复，再返回资料库。无法区分时暂停。

以下示例适用于带 tab.playwright 的宿主。根据当前页面实际可访问名称调整定位器，传入已核对的目标会话绝对地址。整个调用至少留出 120 秒。保持本次下载独占，避免同时下载其他文件。

~~~js
async function downloadFullSize(tab, sourceUrl) {
  const page = tab.playwright
  const dialog = page.getByRole("dialog")
  const link = dialog.getByRole("link", {name: /^(Go to chat|前往聊天|转到对话)$/i})
  const href = await link.getAttribute("href", {timeoutMs: 5000})
  if (!href) throw Error("Missing chat link")
  const target = new URL(sourceUrl)
  const actual = new URL(href, await tab.url())
  if (target.origin !== "https://gemini.google.com" ||
      actual.origin !== target.origin ||
      !/^\/(?:u\/\d+\/)?app\/[\w-]+\/?$/.test(target.pathname) ||
      actual.pathname !== target.pathname ||
      (target.hash && actual.hash !== target.hash)) {
    throw Error("Check chat and reply before downloading")
  }
  const button = dialog.getByRole("button", {
    name: /^(Download full size|下载完整尺寸|下载原图|下载全尺寸图片)$/i
  })
  await button.waitFor({state: "visible", timeoutMs: 5000})
  const pending = page.waitForEvent("download", {timeoutMs: 45000})
    .then(d => d.path({timeoutMs: 60000}))
    .catch(error => ({error}))
  await button.click({timeoutMs: 5000})
  const path = await pending
  if (path?.error) throw path.error
  if (!path) throw Error("No completed download")
  return path
}
~~~

若没有资料库、图片尚未同步或链接无法核对，回到指定会话。使用图片菜单或单图查看器中的下载控件，同样先注册下载事件。Downloading full size 只说明已发起。超时后检查本次下载状态，不能凭下载目录中最新的文件名判断成功。若页面只显示普通下载且无法确认全尺寸，省略 --confirmed-export。不要保存或分享私有会话地址到发布包。

## 复制保存

在技能目录中直接打开 scripts/save.html。若宿主限制本地文件，可从 scripts 所在目录启动只监听本机的临时静态服务器，只提供工具目录，不提供个人下载或项目根目录。

~~~sh
python -m http.server 18948 --bind 127.0.0.1 --directory scripts
~~~

在浏览器打开 http://127.0.0.1:18948/save.html 。从 Gemini 的图片菜单复制，确认复制成功，点击页面的粘贴框后按 Ctrl+V 或 Command+V。某些浏览器的剪贴板读取接口返回空值，仍可尝试正常粘贴。检查预览主体和像素，再使用保存链接。结束后停止自己启动的服务器。
