#!/usr/bin/env python3
"""
简单的本地图片和报告查看器
用于在没有Web服务器的情况下查看训练结果
"""

import os
import sys
from pathlib import Path
import subprocess
import platform

def print_banner():
    """打印横幅"""
    print("=" * 60)
    print("🎯 MambaIR 训练结果本地查看器")
    print("=" * 60)

def check_file_exists(file_path):
    """检查文件是否存在"""
    if os.path.exists(file_path):
        size = os.path.getsize(file_path)
        print(f"✅ {os.path.basename(file_path)} - {size:,} bytes")
        return True
    else:
        print(f"❌ {os.path.basename(file_path)} - 文件不存在")
        return False

def display_report(report_path):
    """显示训练报告"""
    if os.path.exists(report_path):
        print("\n📊 训练报告内容:")
        print("-" * 40)
        with open(report_path, 'r', encoding='utf-8') as f:
            content = f.read()
            print(content)
        print("-" * 40)
    else:
        print(f"❌ 报告文件不存在: {report_path}")

def open_image_with_system_viewer(image_path):
    """使用系统默认程序打开图片"""
    if not os.path.exists(image_path):
        print(f"❌ 图片文件不存在: {image_path}")
        return False
    
    try:
        system = platform.system()
        if system == "Darwin":  # macOS
            subprocess.run(["open", image_path])
        elif system == "Windows":
            subprocess.run(["start", image_path], shell=True)
        else:  # Linux
            # 尝试多个可能的图片查看器
            viewers = ["eog", "feh", "display", "xdg-open"]
            for viewer in viewers:
                try:
                    subprocess.run([viewer, image_path], check=True, 
                                 stdout=subprocess.DEVNULL, 
                                 stderr=subprocess.DEVNULL)
                    print(f"✅ 使用 {viewer} 打开图片")
                    return True
                except (subprocess.CalledProcessError, FileNotFoundError):
                    continue
            
            print("⚠️  无法找到合适的图片查看器")
            print("   请手动打开图片文件:", image_path)
            return False
        
        print("✅ 图片已在系统默认程序中打开")
        return True
        
    except Exception as e:
        print(f"❌ 打开图片时出错: {e}")
        return False

def show_file_info():
    """显示所有相关文件的信息"""
    print("\n📁 文件状态检查:")
    print("-" * 30)
    
    files_to_check = [
        "enhanced_training_visualization.png",
        "training_results_viewer.html", 
        "enhanced_training_report.md",
        "training_visualization.png",
        "training_statistics.md"
    ]
    
    existing_files = []
    for file_name in files_to_check:
        if check_file_exists(file_name):
            existing_files.append(file_name)
    
    return existing_files

def main():
    """主函数"""
    print_banner()
    
    # 检查文件状态
    existing_files = show_file_info()
    
    if not existing_files:
        print("\n❌ 没有找到任何可视化文件!")
        print("   请先运行可视化脚本生成图表")
        return
    
    # 显示报告
    report_files = [f for f in existing_files if f.endswith('.md')]
    for report_file in report_files:
        display_report(report_file)
    
    # 处理图片文件
    image_files = [f for f in existing_files if f.endswith('.png')]
    
    if image_files:
        print(f"\n🖼️  找到 {len(image_files)} 个图片文件:")
        for i, img_file in enumerate(image_files, 1):
            print(f"   {i}. {img_file}")
        
        print("\n选择操作:")
        print("1. 打开所有图片")
        print("2. 选择特定图片")
        print("3. 仅显示文件路径")
        print("0. 退出")
        
        try:
            choice = input("\n请输入选择 (0-3): ").strip()
            
            if choice == "1":
                print("\n🚀 正在打开所有图片...")
                for img_file in image_files:
                    open_image_with_system_viewer(img_file)
                    
            elif choice == "2":
                print("\n请选择要打开的图片:")
                for i, img_file in enumerate(image_files, 1):
                    print(f"   {i}. {img_file}")
                
                img_choice = input("请输入图片编号: ").strip()
                try:
                    img_index = int(img_choice) - 1
                    if 0 <= img_index < len(image_files):
                        selected_img = image_files[img_index]
                        print(f"\n🚀 正在打开: {selected_img}")
                        open_image_with_system_viewer(selected_img)
                    else:
                        print("❌ 无效的选择")
                except ValueError:
                    print("❌ 请输入有效的数字")
                    
            elif choice == "3":
                print("\n📂 文件路径:")
                current_dir = os.getcwd()
                for img_file in image_files:
                    full_path = os.path.join(current_dir, img_file)
                    print(f"   {full_path}")
                    
            elif choice == "0":
                print("👋 再见!")
                return
            else:
                print("❌ 无效的选择")
                
        except KeyboardInterrupt:
            print("\n\n👋 用户取消操作")
            return
    
    # HTML文件信息
    html_files = [f for f in existing_files if f.endswith('.html')]
    if html_files:
        print(f"\n🌐 HTML查看器文件:")
        for html_file in html_files:
            full_path = os.path.join(os.getcwd(), html_file)
            print(f"   📄 {html_file}")
            print(f"   🔗 file://{full_path}")
    
    print(f"\n💡 提示:")
    print(f"   • 当前目录: {os.getcwd()}")
    print(f"   • Web服务器地址: http://localhost:9000/")
    print(f"   • 直接访问HTML: http://localhost:9000/training_results_viewer.html")

if __name__ == "__main__":
    main()