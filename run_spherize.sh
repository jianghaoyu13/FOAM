#!/bin/bash

# 默认参数：如果运行脚本时不加任何参数，就会默认转换 PLANB 这个模型。
# 第1个参数是输入文件，第2个是输出文件，第3个是方法，第4个是深度。
INPUT_MODEL=${1:-"models/PLANB_260409/urdf/0PLANB1.SLDASM.urdf"}
OUTPUT_MODEL=${2:-"models/PLANB_260409/urdf/PLANB_02_spherized.urdf"}
METHOD=${3:-"medial"}
DEPTH=${4:-2}

echo "=================================================="
echo "🚀 开始执行 URDF 球面化转换"
echo "📥 输入文件: $INPUT_MODEL"
echo "📤 输出文件: $OUTPUT_MODEL"
echo "⚙️  转换方法: $METHOD"
echo "🌳 树的深度: $DEPTH"
echo "=================================================="

# 使用你专属 conda 环境中的 Python 来运行转换脚本
/home/CNS2026745318/miniconda3/envs/foam_env/bin/python scripts/generate_sphere_urdf.py \
    --filename="$INPUT_MODEL" \
    --output="$OUTPUT_MODEL" \
    --method="$METHOD" \
    --depth="$DEPTH"
