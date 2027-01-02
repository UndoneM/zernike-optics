# 光学与机械：从成像基础到计算光刻

**[打开在线教程](https://undonem.github.io/zernike-optics/)** · [第 13 章计算光刻](https://undonem.github.io/zernike-optics/#lab68) · [资料来源与模型取舍](https://undonem.github.io/zernike-optics/#refs76)

这是一份面向机械、控制和光学学习者的交互式教程。前 12 章从入瞳与出瞳、波像差、Zernike 展开和扫描成像讲到六镜投影与调校、掩模阴影、切趾、杂散光与复眼照明。[第 13 章的四个实验](#第-13-章实验入口)涵盖曝光、版图优化、全片扫描和双台控制。

## 仓库文件指引

| 功能 | 文件和代码位置 |
| --- | --- |
| 页面与仿真 | [index.html](index.html) 是网页入口，包含正文、样式、JavaScript 和计算模型。可搜索 `engine68`（横线和竖线曝光）和 `compute73`（自绘版图成像）。 |
| 测试 | [tests/](tests/) 下的 Python 脚本检查版图成像、曝光搜索、符号约定、六轴运动、目录和算例图集。Node.js 测试检查 4K 视频的跨片读取。见[运行方法与逐项检查](tests/README.md)。 |
| 720p 播放 | 页面直接读取根目录的 [smooth.mp4](smooth.mp4)，4K 加载失败时也会回到这里。 |
| 4K 播放 | [sw.js](sw.js) 拦截虚拟地址 `course.mp4` 的请求，按 [media.json](media.json) 从 [media/clips/](media/clips/) 读取所需字节。 |
| 离线完整版 | 页面按内嵌清单取齐分片，把编码后的视频放在 [start.bin](start.bin) 与 [end.bin](end.bin) 之间。只改 `index.html` 不会更新离线正文。详见[媒体拼装与校验](media/README.md)。 |
| 发布与换行 | [.nojekyll](.nojekyll) 让 GitHub Pages 直接发布静态文件。[.gitattributes](.gitattributes) 将 `.bin` 标为二进制，禁用 `.html` 的换行转换。 |

## 阅读与下载

| 想做什么 | 从哪里开始 |
| --- | --- |
| 在线阅读、运行仿真或看视频 | 打开[在线版](https://undonem.github.io/zernike-optics/)。点“播放示教视频”默认使用“流畅 720p”，可切换到“超清 4K”。视频共 112 节，约 44 分钟，可从播放器跳回对应正文或实验。 |
| 离线阅读和仿真，不带视频 | [下载 index.html 原文件](https://raw.githubusercontent.com/UndoneM/zernike-optics/main/index.html)，保存后用浏览器打开。无需编译或安装依赖。 |
| 离线阅读并看 4K 视频 | 在[在线版](https://undonem.github.io/zernike-optics/)点“下载离线网页与视频”，浏览器会拼装并校验 `Zernike-Full.html`（约 700 MiB）。保存这一个文件即可断网使用。 |

## 计算光刻研究工具 V2.28

[桌面版源码](https://github.com/UndoneM/litho-desktop) · [V2.28 用户手册](https://github.com/UndoneM/litho-desktop/blob/v2.28/docs/RESEARCH_22.md) · [Windows x64 安装包](https://github.com/UndoneM/litho-desktop/releases/download/v2.28/LithoDesktop-Setup-x64.exe) · [免安装 ZIP](https://github.com/UndoneM/litho-desktop/releases/download/v2.28/LithoDesktop-Windows-x64.zip)

**瞳面能量与切趾**　曝光前可预览照明，计算后可对照入瞳和出瞳的圆形二维热图。图中保留原始离散衍射级次，悬停可读数。出瞳图显示通过物镜后的能量分布，单独的切趾图显示物镜对瞳面各位置的振幅或强度加权。启用实测振幅表后，切趾图也计入表中数据。两类图均可导出为 PNG。

RCWA 自适应增阶时，逐源比较增阶前后的通光复谱。每个照明点的复谱变化连续两次满足容差，才确认该点收敛。照明权重仅用于汇总未确认收敛的源所占的比例。还可对比两个阶数的成像结果。曝光成像、光源与掩模优化、扫描曝光三个主界面的示教同步更新。

首页和第 13 章默认显示本版更新。下拉选版本可直接查看摘要，也可左右滑动或用箭头逐条翻阅。聚焦卡片后按 Home 回到本版，End 跳到最早记录。点「发布页」查看所选版本的完整说明和附件，卡片外的下载按钮始终指向 V2.28。离线可看全部摘要，访问外部链接需要联网。

公开发布记录始于 V1.3。V1.2 和 V1.1 仅有源码标签，V1.0 见项目的复算记录。三者在列表末尾单列，链接指向相应的源码或复算资料。

桌面版 V2.28 的匀速稳定段默认为 6 ms。网页教学仿真的「转场后等待」仍默认为 5 ms。桌面版支持扫描缓冲区外拓和双台转场，可调整六次分段多项式参数并导出系数表。全片可按统一的自定义频率导出双台六轴参考指令 CSV，扫描、转场和稳定阶段均可采样（非闭环反馈）。还可开展伴随优化和全芯片分块计算。

成像 ETC 可分别给平均离焦 MA 和垂向虚化 MSD 设置权重。点『检查更新』可在软件内下载并核验官方安装包，确认后打开安装向导。

桌面版在曝光成像后点『光学虚化』可查看狭缝逐点 XYZ、加权平均与标准差、波像差等分项贡献，还可以按实际版图做逐点衍射复算。

- **RCWA 求解**　并行 RCWA 计算与界面分别在两个进程中运行。新工程 RCWA 光源并行数默认 20，可手动设为 1～64，设为 0 时自动分配。实际并发数受光源数、可用内存和显存限制。RCWA 默认自适应增阶，上限 h=10。「小窗口算例」（benchmark）使用单点照明，默认固定为 h=5。要比较并行性能，请选用多个照明点。GPU 可为不同照明点使用独立 CUDA 流。多源 CPU 并行按照明方向分配任务，cuSOLVER Xgeev 采用 CPU/GPU 混合特征分解。可在日志中核对实际后端、并行度和收敛情况。
- **穿焦漂移对照**　默认的六镜多层膜参考模型（TMM）未经机台标定。瞳面正、负 Y 两侧的透射功率不等时，线条在穿焦过程中可能沿 Y 方向漂移。扫焦后，点击「穿焦漂移」→「计算关闭六镜镀膜的对照」。对照只关闭「六镜投影镀膜（TMM）」，保留掩模 RCWA 和原有结果，可同时查看空中像重心与 H 线显影中心。
- **动态六镜镀膜与掩模缺陷**　按场点和镜面姿态更新各镜的入射角、复反射和偏振响应，可分别研究掩模边缘粗糙度与埋藏缺陷对局部成像的影响。
- **制造规则研究检查**　在版图 CAD 中按晶圆侧尺寸设置阈值，分别检查栅格和原始矢量图元，按规则定位违规点并导出 CSV 或 JSON。结果用于研究初筛，不能用于制造签核。

教程离线包包含网页和教学资料，桌面软件需另行下载。

## 桌面版算例图集

在首页“计算光刻研究工具”卡片上选择曝光成像、联合优化或扫描曝光。点图可放大，左右箭头、键盘方向键或水平滑动可以换图。第 13 章的“查看 11 张 V1.96 实算图”也能打开同一组结果。图片已内嵌，可离线浏览。

| 想核对的结果 | 在桌面版 V1.96 中复算 |
| --- | --- |
| 掩模、空中像、显影、衍射级次与工艺窗口 | 载入示例 12“看清正负二级衍射”，运行扫焦。图集采用 100 nm 节距的 V 线条。右下表的线宽是五条线的平均值，顶部读数对应偏离目标最大的线条。 |
| 锤头、辅助条和照明瞳 | 载入示例 01“规则锤头”或示例 05“参考环带与九工况”，运行光源与掩模优化。前一例统计标称错印面积，后一例的曲线显示九种工况中最大的错印面积。 |
| 96 场扫描、残余离焦与线宽地图 | 载入示例 01，保留默认的 96 场 A 和“仅双台”，先计算扫描规划，再运行全片曝光。规划按每场 17 × 65 点采样，曝光按每场 13 × 19 点采样。 |
| 五面镜的同步指令 | 载入示例 19“五镜动态指令回放”，在扫描规划完成后打开“镜组指令”，选择“三维联动”。 |

图集展示软件内置参数的模拟结果。页面中可搜索 `cases184` 找到图注、算例编号和无损 WebP 图片。更新时需同步离线模板和下载摘要。

## 第 13 章实验入口

- [13.1 扫描曝光与工艺窗口](https://undonem.github.io/zernike-optics/#tools72)　调照明、扫焦面和剂量，找出横线和竖线都能印清的范围。
- [13.2 自绘版图与 SMO / OPC / SRAF](https://undonem.github.io/zernike-optics/#custom73)　画目标图形，优化光源、移动掩模边缘、添加辅助图形，比较显影轮廓。
- [13.3 全片扫描与晶圆地图](https://undonem.github.io/zernike-optics/#scan90)　导入晶圆面形，比较焦面补偿前后的残余离焦。
- [13.4 坐标变换与双台控制](https://undonem.github.io/zernike-optics/#lesson105)　设置六轴轨迹，观察掩模台与晶圆台的同步误差。

## 章节编号与跳转

全部带编号的标题都在树形目录中。`01`、`01.1`、`01.1.1` 分别表示章、节和小节。点击标题跳转到正文。有子项的章和节右侧都有箭头，点击箭头只展开或收起这一支，不会跳转。

输入编号或关键词，目录会自动展开到匹配项，显示从章到小节的路径。例如搜索“零级带”可看到 `12 → 12.2 → 12.2.3`。清空搜索框后，目录恢复搜索前的折叠状态和滚动位置。

原 `13 A` 至 `13 D` 仍可搜索，分别对应 `13.1` 至 `13.4`。[曝光结果](https://undonem.github.io/zernike-optics/#out68)和[焦深与剂量窗口](https://undonem.github.io/zernike-optics/#part79-12-32)分别在 `13.1.2` 和 `13.1.5`。

## 本地运行

### 只检出源码和测试

在空目录中执行以下命令。`--no-cone` 可按文件名选择要检出的内容，跳过视频、分片和离线模板。

```sh
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/UndoneM/zernike-optics.git
cd zernike-optics
git sparse-checkout set --no-cone index.html sw.js media.json LICENSE README.md .gitattributes .nojekyll tests/
git checkout main
```

检出后可直接打开 `index.html` 或[运行测试](tests/README.md)。要补齐视频和模板，在仓库根目录执行 `git sparse-checkout disable`，然后运行下方最后一条命令。

### 含视频的完整仓库

```sh
git clone --depth 1 https://github.com/UndoneM/zernike-optics.git
cd zernike-optics
python -m http.server 8000 --bind 127.0.0.1
```

用 Edge 或 Chrome 打开 <http://127.0.0.1:8000/>。本地测试 4K 播放和离线下载请使用这个地址，部署到远程站点请用 HTTPS。直接双击 `index.html` 时，`file://` 无法注册播放 4K 所需的 Service Worker。

## 维护页面

- **桌面版更新卡片**　用 `gh release list --repo UndoneM/litho-desktop --limit 100 --exclude-drafts` 核对发布记录，用 `gh release view 标签 --repo UndoneM/litho-desktop` 核对正文。把新条目放到 `releases226` 数组首位，格式为 `["版本号", "简短更新"]`。版本号按标签去掉 v，保留末尾的 0。每条建议不超过 48 字，两处卡片共用，不改 `cases184` 图集。发布页按版本生成，发布前检查预留标签，发布后逐一核对手册和下载地址。
- **同步离线版**　同步改首页和第 13 章的版本标记、手册与对照说明，更新两处安装包和 ZIP 链接、算例大图中的安装包链接及 README 下载地址，再按[拼装方法](media/README.md)更新 `start.bin` 和完整 HTML。将完整 HTML 的 SHA-256 回填到 `index.html` 的 `digest`，保留视频版本号。校验在线下载与桌面完整版逐字节一致，复查两份轻量网页及教学包 ZIP。

- **标题与书签**　在 [index.html](index.html) 中，`data-paper` 标记层级，`.secNo` 提供编号，`data-nav` 可指定节或小节的目录短标题，未设置时使用正文标题。`data-target` 可指定实际跳转的容器。保留已有锚点和播放器使用的目标 ID。新增标题时设置独立的 `id` 和 `data-new-heading`，避免改变历史 `part79-*` 书签的顺序。
- **仿真计算**　`compute73` 中的 `solve73`、`opc73`、`serif78` 分别优化光源权重、移动掩模边缘、补偿角点与线端。计算密集的部分在 Web Worker 里运行。

示例采用部分相干成像、几何掩模阴影与阈值显影模型。仿真参数需独立标定，结果不用于制造签核。欢迎通过 [Issues](https://github.com/UndoneM/zernike-optics/issues) 提交可复现的算例或用 Pull Request 改进代码。

## 开源范围

本项目的原创程序代码、测试与配套开发文档采用 [MIT 许可证](LICENSE)，可使用、修改、再分发和商用，须保留版权和许可声明。教学视频、音轨、视频分片及所引用的第三方资料不在本项目的代码授权范围内。第三方材料的权利归原权利人所有。
