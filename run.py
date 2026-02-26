#!/usr/bin/env python3
import os
import sys
import subprocess

def check_dependencies():
    required_packages = [
        'numpy',
        'matplotlib',
        'scipy',
        'streamlit'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"缺少依赖包，正在安装: {', '.join(missing)}")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing)
        print("依赖安装完成!")

def main():
    print("=" * 50)
    print("手术技能基础训练模拟系统")
    print("=" * 50)
    
    check_dependencies()
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.join(script_dir, "app.py")
    
    print(f"\n启动应用: {app_path}")
    print("\n" + "=" * 50)
    print("请在浏览器中打开显示的URL访问系统")
    print("=" * 50 + "\n")
    
    subprocess.run([sys.executable, '-m', 'streamlit', 'run', app_path, 
                   '--server.port', '8501', 
                   '--server.address', 'localhost'])

if __name__ == "__main__":
    main()
