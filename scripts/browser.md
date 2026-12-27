# Browser recipes

使用当前宿主允许的工具。下面的伪代码适用于已提供 tab.playwright 的浏览器环境。先确认目标回复和菜单，按当前页面的无障碍名称定位。不要照抄旧页面的元素编号。

~~~js
const event = tab.playwright.waitForEvent("download", {timeoutMs: 100000})
  .then(d => d.path({timeoutMs: 90000}))
  .catch(() => null)
await verifiedDownloadMenuItem.click()
const path = await event
~~~

将整个操作的运行时限设为至少 210 秒。若工具上限更低，分别检查页面状态和浏览器下载结果。出现 Downloading full size 仅表示已发起。若没有完成路径，保留原会话并说明具体失败阶段。

## 复制保存

在技能目录中直接打开 scripts/save.html。若宿主限制本地文件，可从 scripts 所在目录启动只监听本机的临时静态服务器，只提供工具目录，不提供个人下载或项目根目录。

~~~sh
python -m http.server 18948 --bind 127.0.0.1 --directory scripts
~~~

在浏览器打开 http://127.0.0.1:18948/save.html 。从 Gemini 的图片菜单复制，确认复制成功，点击页面的粘贴框后按 Ctrl+V 或 Command+V。某些浏览器的剪贴板读取接口返回空值，仍可尝试正常粘贴。检查预览主体和像素，再使用保存链接。结束后停止自己启动的服务器。
