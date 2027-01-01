# 光学与机械：从成像基础到计算光刻

[在线阅读](https://undonem.github.io/zernike-optics/) · [曝光仿真](https://undonem.github.io/zernike-optics/#lab68) · [自绘版图、SMO 和 OPC](https://undonem.github.io/zernike-optics/#custom73) · [资料来源](https://undonem.github.io/zernike-optics/#refs76)

面向机械、控制和光学学习者的交互式教程。前半部分介绍入瞳与出瞳、波像差、Zernike 展开和扫描成像，随后讨论六镜调校、掩模阴影、切趾和杂散光。最后可以画版图、调照明、搜索焦面和剂量，比较校正前后的轮廓。

## 单文件阅读

直接下载 [index.html](https://raw.githubusercontent.com/UndoneM/zernike-optics/main/index.html)，保存后用浏览器打开即可阅读和运行仿真。页面、样式、JavaScript 和计算模型都在这个文件里，无需编译或安装依赖。单独保存的页面不含视频。需要带视频的单文件时，请在[在线版](https://undonem.github.io/zernike-optics/)点击“下载离线网页与视频”，保存 `Zernike-Full.html`。

## 只检出源码和测试

在空目录中执行以下命令。使用 `--no-cone` 明确选择根目录文件，跳过 `smooth.mp4`、离线模板和全部视频分片。

```sh
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/UndoneM/zernike-optics.git
cd zernike-optics
git sparse-checkout set --no-cone index.html sw.js media.json LICENSE README.md .gitattributes .nojekyll tests/
git checkout main
```

此时可直接打开 `index.html` 或运行下方测试。若要在本地播放视频或生成离线完整版，执行 `git sparse-checkout disable` 补齐文件，再启动本地服务。

## 含视频的完整仓库

```sh
git clone --depth 1 https://github.com/UndoneM/zernike-optics.git
cd zernike-optics
python -m http.server 8000 --bind 127.0.0.1
```

在 Edge 或 Chrome 打开 <http://127.0.0.1:8000/>，点击“播放示教视频”。默认播放流畅 720p，可切换到 4K。请通过本机 HTTP 服务或 HTTPS 使用 4K 和离线下载功能，直接打开本地文件无法注册 Service Worker。

## 运行测试

在仓库根目录运行以下命令。数值测试需要 Python 3.10 或更高版本、NumPy 和可从命令行调用的 Node.js。后四个脚本还需要 Python 版 Playwright 和已安装的 Microsoft Edge。只运行可信版本的测试代码。

```sh
python -m pip install numpy playwright
python tests/test_optics.py
python tests/verify_exposure.py
python tests/verify_signs.py
python tests/verify_stage.py
python tests/verify_outline.py
```

- [test_optics.py](tests/test_optics.py) 检查平移、对称性、偏振、扩散和衍射数值对照等九组算例。
- [verify_exposure.py](tests/verify_exposure.py) 检查曝光、焦面与剂量搜索。可通过环境变量 `BROWSER_CHANNEL=chrome` 改用 Chrome。
- [verify_signs.py](tests/verify_signs.py) 检查切换符号约定前后的图像和导出数据是否一致。
- [verify_stage.py](tests/verify_stage.py) 检查六轴运动与扫描离焦。也可指定站点运行，例如 `python tests/verify_stage.py http://127.0.0.1:8000/`。
- [verify_outline.py](tests/verify_outline.py) 检查桌面和手机宽度下的标题层级、字号、目录搜索、旧书签与视频回跳。

## 章节编号与跳转

正文按 `01`、`01.1`、`01.1.1` 区分章、节和小节。左栏默认仅展示主要条目，输入完整编号可查找更细的推导。原 `13 A` 至 `13 D` 对应 `13.1` 至 `13.4`，曝光结果和焦深窗口分别在 `13.1.2` 和 `13.1.5`。

每个标题的 `data-paper` 标记层级，`.secNo` 提供编号，`data-nav` 提供侧栏短标题，`data-target` 可指定要展开的容器。省略 `data-nav` 的小节仍能搜索。请保留既有锚点及播放器使用的目标 ID。新增标题时设置独立的 `id` 和 `data-new-heading`，避免改变历史 `part79-*` 书签的顺序。

## 维护页面和视频

在 [index.html](index.html) 中搜索 `engine68` 定位 H/V 仿真，搜索 `compute73` 定位自绘版图曝光。`solve73`、`opc73`、`serif78` 分别处理光源权重、移边与补块。计算密集的部分在 Web Worker 里运行。

| 位置 | 用途 |
| --- | --- |
| `smooth.mp4` | 720p 直连视频。保留根目录网址，旧页面和 4K 回退均使用它。 |
| [sw.js](sw.js)、[media.json](media.json) | `sw.js` 在站点根作用域内按清单响应 `course.mp4` 的字节范围请求。`course.mp4` 是虚拟网址，无需另放一份 MP4。 |
| [media/clips/](media/clips/) | 4K 视频分片，按清单顺序拼接。每片 4 MiB，末片可较短。文件名中的 20 位十六进制数是该片 SHA-256 的前 20 位。 |
| `start.bin`、`end.bin` | 下载器按原始字节读取的离线 HTML 前后两段。仅修改线上页面不会同步更新离线版。 |

1. 生成器应同时写出 `media.json` 的 `[clips, total, step]` 和 `index.html` 内的 `[clips, total, step, digest, version]`。两处前三项必须相同。使用 `media/clips/clip-ee6675baac89a739699b.bin` 这样的相对 URL，保留正斜杠，不加站点前缀。更新分片时连同两处清单一起发布。
2. 按清单顺序合并视频，检查分片摘要、总字节数 `total` 与整段 MP4 的 SHA-256 前 16 位 `version`。离线下载器把连续视频流每 786432 字节分为一组，分别做 Base64 编码并包进 `application/x-course-data` 脚本，再拼上前后两段。分组会跨越分片边界。`digest` 是最终 HTML 的完整 SHA-256。只迁移路径时保留所有媒体字节、模板、换行、`version` 和 `digest`。
3. 发布前在站点子路径下测试 720p、切换 4K、跨分片拖动和离线下载。用 `sha256sum Zernike-Full.html` 或 PowerShell 的 `Get-FileHash Zernike-Full.html -Algorithm SHA256` 核对 `digest`，再断网打开文件检查视频。

**旧地址兼容范围**　新版 `sw.js` 能处理旧清单和受其控制的旧页面发出的根目录 `clip-*.bin` 请求。未被接管的旧页面请刷新后重新下载。外部程序应读取 `media.json`，将路径相对于清单所在目录解析。旧分片直链没有静态重定向，若需复现迁移前的路径，可固定使用提交 `3acf384` 的文件和清单。

示例采用部分相干成像、几何掩模阴影与阈值显影模型。仿真参数需独立标定，结果不用于制造签核。欢迎通过 Issues 提交可复现的算例或用 Pull Request 改进代码。

## 开源范围

本项目的原创程序代码、测试与配套开发文档采用 [MIT 许可证](LICENSE)，可使用、修改、再分发和商用，须保留版权和许可声明。教学视频、音轨、视频分片及所引用的第三方资料不在本项目的代码授权范围内。第三方材料的权利归原权利人所有。
