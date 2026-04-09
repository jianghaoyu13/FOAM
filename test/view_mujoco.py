import mujoco
import mujoco.viewer
import time
import sys
import os

def main():
    # 允许通过命令行参数传入模型路径，如果没有传入，则默认加载 PLANB 模型
    urdf_path = sys.argv[1] if len(sys.argv) > 1 else "models/planb_260408/urdf/planb_260408_spherized.urdf"
    
    # 将相对路径转换为绝对路径以防止由于执行目录不同导致的找不到文件问题
    urdf_path = os.path.abspath(urdf_path)
    
    print(f"正在加载模型: {urdf_path}")
    
    try:
        # MuJoCo 默认不允许连杆的质量或惯量太小（为0），而有些 URDF 缺失了合理的物理参数。
        # 这里我们在内存中读取 URDF 文本，并动态向其中注入 MuJoCo 专用的 compiler 标签以允许极小质量和惯量。
        with open(urdf_path, 'r', encoding='utf-8') as f:
            urdf_text = f.read()
        
        # 寻找 <robot> 标签并向其后注入 <mujoco> 配置项
        mujoco_tag = '\n  <mujoco> <compiler boundmass="1e-5" boundinertia="1e-5" /> </mujoco>\n'
        
        if '<robot' in urdf_text:
            # 找到 <robot ...> 标签的结束符 '>'
            robot_end_idx = urdf_text.find('>', urdf_text.find('<robot')) + 1
            urdf_text = urdf_text[:robot_end_idx] + mujoco_tag + urdf_text[robot_end_idx:]
            
        model = mujoco.MjModel.from_xml_string(urdf_text)
        data = mujoco.MjData(model)
        
        print("启动 MuJoCo 渲染器...")
        # 启动交互式查看器
        with mujoco.viewer.launch_passive(model, data) as viewer:
            while viewer.is_running():
                # 进行一步物理仿真
                mujoco.mj_step(model, data)
                # 同步查看器状态
                viewer.sync()
                # 稍微休眠以匹配实时运行速度
                time.sleep(model.opt.timestep)
                
    except Exception as e:
        print(f"加载或渲染时发生错误: {e}")

if __name__ == "__main__":
    main()