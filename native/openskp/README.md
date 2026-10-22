# OpenSKP → DIM 转换工具

这是基础版唯一的 SKP 转换后端。使用
[OpenSKP](https://github.com/iamahsanmehmood/openskp) C++ 解析库，固定提交
`13ae161fa0108647a04ad5730776120bb6fe8c83`，通过 pybind11 编译成
`importers/openskp/_openskp.cp38-win_amd64.pyd`。运行需要基础版 CPython 3.8
x64、PySide2 和当前 editor2；不需要 OpenSKP Python 包或 SketchUp SDK DLL。

## 使用

在基础版根目录执行（建议每个转换任务独立启动一个进程）：

```powershell
C:\python\Python38\python.exe editor.py --convert-openskp "D:\models\input.skp" "D:\models\output.dim"
```

打包后同样使用：

```powershell
.\DeepDrawBase.exe --convert-openskp "D:\models\input.skp" "D:\models\output.dim"
```

主程序文件菜单的“导入 SketchUp”也使用此后端，在独立进程完成转换后进入组件放置。
SketchUp SDK 后端及其命令行入口已移除。源文件不修改；输出必须
为 `.dim`，父目录须存在。成功时原子替换已有输出；解析或构建失败不覆盖旧输出。
未打包运行时警告写入标准输出、异常写入标准错误。现有打包配置为无控制台程序，
需要查看详细警告时使用 Python 命令。退出码 0 表示完成，非 0 表示失败。

## 构建

需要 VS2019 C++ x64、CMake 3.21+、Python 3.8 x64 和 `pybind11==3.0.4`：

```powershell
.\scripts\build_openskp.ps1 -Install
```

首次配置会下载固定版本的 OpenSKP 及其 miniz、TinyGLTF、FlatBuffers 依赖。
也可使用已经检出的相同提交：

```powershell
.\scripts\build_openskp.ps1 -Install -SourceDirectory .\build\openskp-upstream
```

源目录覆盖仅用于开发，应保持与固定提交一致。构建缓存位于 `build/openskp`，
运行时无需上游源码目录。发布包包含扩展及 `importers/openskp/licenses` 中的许可证。
`build_base.cmd` 会检查扩展是否存在；项目及打包清单均已纳入新后端。

## 数据转换

`native/openskp/bindings.cpp` 读取拥有独立内存的 Python 记录；
`importers/openskp/import_model.py` 用 `CEntityFactory` 构造顶点、共享边、
面环/孔洞、共享组件定义、嵌套实例、隐藏/软/平滑边、材质、纹理和可用的图层。
最后调用 `engine.model_files.save_sketchup_model` 写当前 pickle DAI（payload 3）。
不改变现有序列化记录身份或格式。

坐标由英寸转换到厘米。固定版本的 OpenSKP 实际实例矩阵为 13 个数
（3×3 行优先线性部分、3 个位移、齐次除数），虽然上游头文件注释写 4×4。
转换器依据实际布局转换，并保留旋转、镜像、非均匀缩放和齐次除数。
OpenSKP UV 为纹理到面坐标的矩阵，与现有 SDK UVHelper 的方向不同。
普通纹理直接保留内嵌图像字节。调色材质通过 `texture_color.py` 将材质颜色
烘焙到像素，保存无损 PNG，保留尺寸和原始 alpha；材质透明度独立保留。
颜色烘焙按每个材质分别执行，不会因共用原图而串色。

现代格式使用解析出的 HSL shift / tint 模式。固定 OpenSKP 的旧 MFC 解析器
没有解出真正的调色模式（返回的 1 是推定值），因此旧格式使用 HSL shift
保留原图色彩差异，并输出提示。这是 SDK 调色的近似实现，不保证逐像素一致。
沙发 `eqcz31` 及三个靠垫材质有 SDK PNG 像素对照回归，平均每通道误差小于 2/255。

## 范围与限制

- 文件版本兼容性由固定 OpenSKP 决定，并非所有 SKP 都保证成功。
- 公开定义没有组/组件区分标记，导入统一为普通组件；图片标记保留。
- 基础版面只表达正面材质。背面材质不导入，并输出警告。
- 投影纹理按面平面近似；不可逆 UV 改用默认映射；两种情况都输出警告。
- 注释、尺寸、剖切面和辅助几何不转换；检测到时输出警告。
- 场景、相机、样式、动态组件/自定义属性、朝向相机行为和曲线语义未迁移。
  曲线已有的边几何仍保留。
- 图层信息受上游限制：部分旧格式面的图层、现代格式的图层隐藏状态及边的
  图层归属未由公开结构完整提供。
- 缺失引用、断开的面环、递归组件及非法坐标拒绝转换，避免保存损坏拓扑。

## 验证

```powershell
python native/openskp/tests/check_import.py
python native/openskp/tests/check_texture_color.py
python tests/run_checks.py
```

专项检查使用已保存的几何/材质参考数据和纹理像素样本，验证孔洞、共享定义、
变换、PNG 烘焙、透明度、DIM 重读和失败时原子保护。测试及发行版均不需要 SDK。
参考数据只含测试模型及预期结果，不包含 SDK 程序、头文件或库。
