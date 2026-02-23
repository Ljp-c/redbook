import pyautogui
import time
import sys

def get_mouse_position():
    try:
        print("=" * 60)
        print("UI 元素坐标获取工具")
        print("=" * 60)
        print("\n使用说明：")
        print("1. 将鼠标移动到目标UI元素上")
        print("2. 等待3秒钟，程序会自动记录当前坐标")
        print("3. 按 Ctrl+C 退出程序\n")
        print("=" * 60)
        print("\n开始监听鼠标位置...\n")
        
        last_pos = None
        
        while True:
            current_pos = pyautogui.position()
            
            if current_pos != last_pos:
                last_pos = current_pos
                print(f"\r当前鼠标位置: X={current_pos[0]:4d}, Y={current_pos[1]:4d}", end="")
                sys.stdout.flush()
            
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n\n" + "=" * 60)
        print("程序已退出")
        print("=" * 60)
    except Exception as e:
        print(f"\n发生错误: {e}")

if __name__ == "__main__":
    try:
        get_mouse_position()
    except ImportError:
        print("错误：未找到 pyautogui 库")
        print("请先安装依赖：pip install pyautogui")
