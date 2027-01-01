# 教学视频与离线网页

[返回仓库首页](../README.md) · [在线播放](https://undonem.github.io/zernike-optics/) · [分片顺序与命名](clips/README.md)

本目录的 [clips/](clips/) 只存放 4K 视频分片和分片说明。4K 播放按需取片，离线下载取齐所有分片。两者共用视频数据，各自读取一份清单。

## 播放时怎样取视频

- **流畅 720p**　点“播放示教视频”后，播放器直接请求 [smooth.mp4](../smooth.mp4)。4K 连接失败或长时间缓冲时会回退到它，旧页面也依赖这个根目录地址。
- **超清 4K**　切换清晰度时，[index.html](../index.html) 中的 `change60()` 注册 [sw.js](../sw.js)。Service Worker 接管页面后，播放器从原进度请求 `course.mp4?v=…`。这是站点作用域内的虚拟地址，无需另存一份 MP4。

`sw.js` 中的 `streamVideo()` 读取 [media.json](../media.json) 的 `[clips, total, step]`。`clips` 是有序路径列表，`total` 是整段视频的字节数，`step` 是分片步长。拖动进度条时，播放器用 `Range` 请求一段字节。起始位置除以 `step`，商的整数部分是从零开始的分片下标，余数是片内偏移。请求跨界时，脚本接着读下一片，返回 `206 Partial Content`。

分片偏移量按原始 MP4 字节计算。若服务器返回的范围或总长度与清单不符，或拒绝了有效的偏移量，播放器会重新请求完整的那一片，跳过前面已读的字节，再接着播放。单次回退最多需要多读取一个分片。

## “下载离线网页与视频”怎样生成单文件

下载按钮直接使用 [index.html](../index.html) 内的 `[clips, total, step, digest, version]`。无需先播放视频或切到 4K，也不经过 `course.mp4`。

1. `allParts()` 并行取回分片，把下标为 `i` 的分片写到字节偏移 `i × step` 处，还原连续的 4K MP4 字节流。
2. 从头按 **786,432 字节**一组切分视频流，末组取剩余字节。每组单独做 Base64 编码，包在 `<script type="application/x-course-data">…</script>` 中，末尾加一个 LF。分组会跨越分片边界，不能逐片独立编码。
3. 按原始字节依次拼入 [start.bin](../start.bin)（离线正文、样式和仿真代码）、所有数据块、[end.bin](../end.bin)（章节表、离线播放器和页面结尾）。浏览器计算整个 HTML 的 SHA-256，与 `digest` 一致才保存为 `Zernike-Full.html`。
4. 断网打开文件并点击播放时，`end.bin` 中的 `unpack()` 依次解码数据块，创建 `video/mp4` Blob，核对视频字节数后交给播放器。

## 更新与校验

- **改网页**　离线正文来自模板。要同步网页改动，需更新相应模板并重新计算 `digest`。只迁移路径时保留媒体和模板的原始字节、换行、`version` 与 `digest`。
- **换视频**　按[分片规则](clips/README.md)检查分片摘要、顺序和总字节数。`version` 取整段 4K MP4 的 SHA-256 前 16 位。同步检查 720p 文件、两版播放器的章节时间和 `end.bin` 中的长度校验。两份清单的前三项必须完全一致，更新分片时一起发布。
- **核对路径**　清单使用 `media/clips/clip-ee6675baac89a739699b.bin` 这样的相对 URL，保留正斜杠，不加站点前缀。外部程序应相对 `media.json` 所在目录解析路径。
- **发布前**　在站点子路径下试播 720p、切换 4K、跨分片拖动并下载离线版。用 `sha256sum Zernike-Full.html` 或 PowerShell 的 `Get-FileHash Zernike-Full.html -Algorithm SHA256` 对照 `digest`，再断网打开文件检查视频。

**旧地址兼容范围**　`sw.js` 能识别旧清单中的裸文件名，也能把已接管页面对根目录 `clip-*.bin` 的 GET 和 HEAD 请求映射到 `media/clips/`。未被接管的旧页面请刷新后重新下载。旧分片直链没有静态重定向，要复现旧路径可使用[迁移前的提交 3acf384](https://github.com/UndoneM/zernike-optics/tree/3acf384d66a9cc22be490c3fd6758e86da893af4)中的文件和清单。
