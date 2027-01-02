# 网页测试

[返回仓库首页](../README.md) · [被测页面](../index.html) · [媒体校验方法](../media/README.md)

六个 Python 脚本默认都使用仓库里的 `index.html`，无需视频分片或本地服务器。只运行可信版本的代码，数值测试会从 HTML 提取并执行 JavaScript，浏览器测试会运行页面脚本。

## 在仓库根目录运行

使用 Python 3.10 或更高版本。数值测试需要 NumPy 和命令行可用的 `node`（Node.js），无需浏览器。

```sh
python -m pip install numpy
python tests/test_optics.py
```

五个浏览器脚本使用 Python 版 Playwright，默认启动已安装的 Microsoft Edge。前三个还使用 NumPy。

```sh
python -m pip install numpy playwright
python tests/verify_exposure.py
python tests/verify_signs.py
python tests/verify_stage.py
python tests/verify_outline.py
python tests/verify_gallery.py
```

- `verify_exposure.py`、`verify_outline.py` 和 `verify_gallery.py` 支持设置环境变量 `BROWSER_CHANNEL=chrome`，改用已安装的 Chrome。`verify_signs.py` 和 `verify_stage.py` 固定使用 Edge。
- `verify_stage.py`、`verify_outline.py` 和 `verify_gallery.py` 可把站点 URL 作为第一个参数，例如 `python tests/verify_stage.py http://127.0.0.1:8000/` 或 `python tests/verify_outline.py http://127.0.0.1:8000/`。使用上述本机地址时，请先启动[本地服务](../README.md#含视频的完整仓库)。

## 每个脚本检查什么

### [test_optics.py](test_optics.py) · 自绘版图成像

Node.js 从页面提取 `compute73`，只运行预览模式。九组测试覆盖镜像对称、平移、重叠矩形的并集、光源权重归一化与采样、多视场加权、偏振、扩散、衍射数值对照和显影面积。NumPy 在 289 个采样点独立计算衍射强度，并对矩形、椭圆、三角形检查目标面积、多印、漏印及总误差。

### [verify_exposure.py](verify_exposure.py) · 扫焦与剂量搜索

脚本在内存里给页面加入测试入口，用 Playwright 拦截本地请求，无需实际监听 19119 端口。

- 在 −47、0、+47 nm 三个焦面，将 `engine68` 的横线和竖线（H/V）强度剖面与独立平面波求和对照。检查扫焦和单焦面计算的一致性、视场贡献、杂散光参数传递和带外光对平均剂量的影响。
- 改变横线、竖线和点的尺寸，检查强度非负且有限、线宽联动、薄掩模和厚掩模的图像中心值与扫焦曲线一致，以及图形连通提示。
- 先只扫焦，再联合搜索焦面与剂量。改变剂量时检查焦面不变、指标和图像更新，再验证能返回原最优点。自动搜索分别按 H/V 共同达标、仅 H、仅 V 求解，与密集剂量扫描的最大相对线宽误差对照。

### [verify_signs.py](verify_signs.py) · 显示符号与导出结果

在 320 至 1440 像素的 11 种宽度下检查顶部控件互不遮挡。导入峰谷差为 1000 nm 的晶圆面形，运行三场扫描，反复切换像面位置和离焦的符号约定。核对晶圆台位置与离焦读数，并在切换和重新计算后比对 11 幅画布的合并摘要与 5 份导出文件各自的 SHA-256。导出内容包括局部六轴补偿、扫描与换场路径、全部采样、六轴指令和曝光结果。

### [verify_stage.py](verify_stage.py) · 六轴运动与扫描离焦

独立计算旋转后的原点，核对晶圆台（WS）和掩模台（RS）六轴数据的编码与解码能否还原输入。下发指令，检查导出 CSV 的末行参考值及单位。关闭补偿和控制回路后，逐点比较狭缝扫描的 `focus_nm`。掩模轴向增加 16 nm 时，离焦相对基线增加 1 nm，晶圆再增加 1 nm 时回到基线。

### [verify_outline.py](verify_outline.py) · 目录、布局与跳转

- 在 1920、1440 和 390 像素宽度下核对 13 章的三级编号、字号、标题与目录的顺序和父子关系，检查重复 ID、失效锚点、侧栏与正文对齐及横向溢出。
- 反复开合第 13 章与 `13.1`，确认箭头开合不会触发跳转，核对展开状态和实际可见项，检查全部展开、全收起、按编号或关键词搜索时显示的路径，以及清空后折叠状态和滚动位置的恢复。
- 用 `05B`、`12.2B`、`13 C` 等旧编号和现行编号验证跳转位置、折叠正文展开及手机端侧栏收起。另测直接打开历史书签 `#part79-1-2`，以及模拟点击播放器的“进入交互仿真”链接跳回 `#out68` 的曝光结果标题。

### [verify_gallery.py](verify_gallery.py) · 桌面版更新与算例图集

逐条核对首页和第 13 章的版本选项、更新摘要、页码与历史链接。测试循环翻页、Home、End 和手机滑动，确认查看早期记录时安装包、免安装 ZIP 和手册仍指向当前版本。

检查首页和第 13 章的两个入口、三项功能和内嵌截图，逐张解码后对照小图与大图的页码、标题和分类。在桌面、手机竖屏和横屏下测试循环翻页、键盘操作、原图模式和关闭后的焦点恢复。手机竖屏额外模拟左右滑动和点击。

### [video_ranges.test.mjs](video_ranges.test.mjs) · 4K 视频跨片读取

在仓库根目录用 Node.js 20 或更高版本运行 `node --test tests/video_ranges.test.mjs`。脚本用三段短数据模拟播放器拖动进度条，检查服务器忽略范围、返回错误片长、拒绝请求或网络中断时，取回的字节是否正确。另测不足一整片的视频末尾和越界请求。

以上测试无需实际播放视频或下载离线完整版。发布前请另按[媒体说明](../media/README.md#更新与校验)检查线上播放与离线文件摘要。
