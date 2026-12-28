# 光学与机械：从成像基础到计算光刻

[在线阅读](https://undonem.github.io/zernike-optics/) · [曝光仿真](https://undonem.github.io/zernike-optics/#lab68) · [自绘版图、SMO 和 OPC](https://undonem.github.io/zernike-optics/#custom73) · [资料来源](https://undonem.github.io/zernike-optics/#refs76)

面向机械、控制和光学学习者的交互式教程。前半部分介绍入瞳与出瞳、波像差、Zernike 展开和扫描成像，随后讨论六镜调校、掩模阴影、切趾和杂散光。最后可以画版图、调照明、搜索焦面和剂量，比较校正前后的轮廓。

## 只下载源码

在空目录中执行以下命令，可以跳过视频。仿真由浏览器本地运行，不需要后端或编译工具。

```sh
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/UndoneM/zernike-optics.git
cd zernike-optics
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone index.html sw.js LICENSE README.md test_optics.py
git checkout main
python -m http.server 8000 --bind 127.0.0.1
```

打开 http://127.0.0.1:8000/ 。也可以直接下载 [index.html](https://raw.githubusercontent.com/UndoneM/zernike-optics/main/index.html) 查看交互内容。仅下载源码时，本地视频和内嵌视频版下载不可用。

## 含视频的完整仓库

```sh
git clone --depth 1 https://github.com/UndoneM/zernike-optics.git
cd zernike-optics
python -m http.server 8000 --bind 127.0.0.1
```

## 修改和验证

- [index.html](index.html) 包含页面、样式、原生 JavaScript 和计算模型。编辑后刷新即可查看。搜索 `engine68` 定位 H/V 仿真，搜索 `compute73` 定位自绘版图曝光，`solve73`、`opc73`、`serif78` 分别处理光源权重、移边与补块。计算密集的部分在 Web Worker 里运行。
- [sw.js](sw.js) 为视频分片提供流式读取。修改网页时请留意 `start.bin` 与 `end.bin` 是离线版 HTML 的前后部分，单独编辑线上 HTML 不会重建离线版。
- 安装 Python 3、NumPy 与 Node.js，运行 `python test_optics.py`，检查平移、对称性、偏振、扩散和衍射数值对照等九组测试。只运行可信版本的测试代码。
- 示例采用部分相干成像、几何掩模阴影与阈值显影模型。仿真参数需独立标定，结果不用于制造签核。欢迎通过 Issues 提交可复现的算例或用 Pull Request 改进代码。

## 开源范围

本项目的原创程序代码、测试与配套开发文档采用 [MIT 许可证](LICENSE)，可使用、修改、再分发和商用，须保留版权和许可声明。教学视频、音轨、视频分片及所引用的第三方资料不在本项目的代码授权范围内。第三方材料的权利归原权利人所有。
