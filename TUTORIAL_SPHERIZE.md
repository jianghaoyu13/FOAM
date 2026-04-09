# 🤖 FOAM: URDF 自动球面化转换与可视化指南

本文档总结了如何基于 `foam` 工具包，将包含复杂 3D 网格（Mesh）的原始 `xxx.urdf` 机器人模型，转换为由多个近似球体（Spheres）构成的 `xxx_spherized.urdf` 模型，并在 MuJoCo 动力学引擎中验证和可视化这些碰撞球体。

---

## 1. 环境配置与安装

在开始使用前，请确保你已经激活了你的 Python 虚拟环境（如 Conda 环境等）。

### 1.1 安装依赖并安装 FOAM 库
为了解决底层 C++ 外部编译文件（如 `manifold_old.exe` 等）无法被正确链接和调用的问题，**必须以本地可编辑模式（Editable Mode）** 对源码进行安装。

进入 `foam` 根目录后，执行以下命令：
```bash
# 1. 安装项目基础依赖（如 trimesh, fire 等）
pip install -r requirements.txt

# 2. 将 foam 以可编辑模式安装到当前 Python 环境中（千万不要漏掉最后那个点 '.'）
pip install -e .

# 3. 安装仿真引擎 mujoco（用于后续可视化验证）
pip install mujoco
```

---

## 2. URDF 模型球面化转换

### 2.1 原理简述
输入是一个原始的 `.urdf` 文件，该文件通过 `<mesh filename="..." />` 的形式引用了外部的三维网格（`.STL` 或 `.OBJ`）零件。
`foam` 算法会加载并读取这些外部三维网格，计算其形状结构（如利用中轴树 Medial Axis），自动生成一堆严丝合缝的大小球体，最后将新的 `<sphere>` 标签写回替换原来的 `<mesh>` 碰撞标签，输出一个全新的 `_spherized.urdf`。

> ⚠️ **注意**：进行转换前，请务必检查原 `.urdf` 文件中 `<mesh filename="...">` 的路径是否正确有效。如果相对路径发生错乱（如原本针对上级目录的 `../meshes/` 写成了当前目录的 `./meshes/`），会导致程序报 `string is not a file` 异常。

### 2.2 转换命令行
你可以直接使用官方内置的 `scripts/generate_sphere_urdf.py` 脚本。

**命令示例：**
```bash
python scripts/generate_sphere_urdf.py \
    --filename="model/你的模型/xxx.urdf" \
    --output="model/你的模型/xxx_spherized.urdf" \
    --method="medial" \
    --depth=2
```

**核心参数说明：**
* `--filename`: 原 URDF 文件路径。
* `--output`: 转换后得出的 URDF 生成路径。
* `--method`: 球面化算法底层（推荐 `medial` 自适应中轴近似）。
* `--depth`: 递归深度（通常为 1 或 2，数字越大球体越多，贴合越精细，但转换耗时越长，仿真计算量也越高）。

### 2.3 使用一键脚本 (可选)
如果嫌每次输入上述长命令太麻烦，可以创建一个 `run_spherize.sh`：
```bash
#!/bin/bash
INPUT_MODEL=${1:-"model/PLANB_urdf_tcp_260212/urdf/PLANB_urdf_260212.urdf"}
OUTPUT_MODEL=${2:-"model/PLANB_urdf_tcp_260212/urdf/PLANB_spherized.urdf"}
METHOD=${3:-"medial"}
DEPTH=${4:-2}

python scripts/generate_sphere_urdf.py --filename="$INPUT_MODEL" --output="$OUTPUT_MODEL" --method="$METHOD" --depth="$DEPTH"
```
赋予执行权限后（`chmod +x run_spherize.sh`），直接运行 `./run_spherize.sh` 即可。

---

## 3. 在 MuJoCo 中可视化验证

球面化转换成功后，如何判断这些小球生成的位置对不对呢？可以使用 MuJoCo 进行原生的可视化查看。

### 3.1 可视化脚本 (view_mujoco.py)
由于一些 URDF 的原始连杆（Link）并没有声明真实的物理质量与惯量，MuJoCo 作为严格的动力学引擎默认会报错（`Error: mass and inertia must be larger than mjMINVAL`）。我们需要在脚本中热注入 `<mujoco><compiler boundmass="1e-5" boundinertia="1e-5" /></mujoco>` 标签来放宽引擎限制。

在 `test` 目录下创建 `view_mujoco.py` 并写入：
```python
import mujoco
import mujoco.viewer
import time
import sys
import os

def main():
    urdf_path = sys.argv[1] if len(sys.argv) > 1 else "model/PLANB_urdf_tcp_260212/urdf/PLANB_spherized.urdf"
    urdf_path = os.path.abspath(urdf_path)
    
    print(f"✅ 正在加载模型: {urdf_path}")
    
    with open(urdf_path, 'r', encoding='utf-8') as f:
        urdf_text = f.read()
    
    # 动态向内存中注入 MuJoCo compiler 配置，允许微小质量，解决转模后0质量崩溃问题
    mujoco_tag = '\n  <mujoco> <compiler boundmass="1e-5" boundinertia="1e-5" /> </mujoco>\n'
    if '<robot' in urdf_text:
        robot_end_idx = urdf_text.find('>', urdf_text.find('<robot')) + 1
        urdf_text = urdf_text[:robot_end_idx] + mujoco_tag + urdf_text[robot_end_idx:]
        
    model = mujoco.MjModel.from_xml_string(urdf_text)
    data = mujoco.MjData(model)
    
    print("🚀 启动 MuJoCo 渲染器...")
    with mujoco.viewer.launch_passive(model, data) as viewer:
        while viewer.is_running():
            mujoco.mj_step(model, data)
            viewer.sync()
            time.sleep(model.opt.timestep)

if __name__ == "__main__":
    main()
```

### 3.2 运行观察
```bash
python test/view_mujoco.py model/你的模型/xxx_spherized.urdf
```
**关键步骤：**
1. 运行后，会自动弹出一个 MuJoCo 交互式渲染窗口。
2. 在界面右侧的控制面板中，点击 **Rendering** 选项卡。
3. 取消勾选 **Visual**（或者按下键盘 `0` 键）。
4. 勾选 **Collision**（或者按快捷键 `C` 键）。

你就能清晰地看到，原本基于复杂 `mesh` 的模型，已经完美转变成了一簇簇用来做快速碰撞检测的小球结构了！