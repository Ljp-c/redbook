#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能体监控与自动化点击脚本
功能：
1. 持续监控 agent_state.json 文件的 phase 字段变化
2. 当 phase 值改变时，执行顺序点击操作
3. 顺序点击：读取文件 → 点击固定UI元素 → 点击智能体按钮
4. 支持平滑鼠标移动和真实人类操作模拟
"""

# ============================================
# 导入必要的库
# ============================================
import json          # JSON文件解析
import time          # 时间控制
import os            # 文件路径操作
import logging       # 日志输出
import random        # 随机数生成
from typing import Optional, Dict, Any, Tuple  # 类型注解
import stat          # 文件状态检测

# ============================================
# 尝试导入 pyautogui 库（用于鼠标操作）
# ============================================
try:
    import pyautogui
except ImportError:
    pyautogui = None  # 如果未安装，则设为 None，使用模拟模式


class AgentMonitor:
    """
    智能体监控器类
    负责：
    - 读取和监控状态文件
    - 检测 phase 值变化
    - 执行鼠标点击操作
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化方法
        参数：
            config: 可选的配置字典，用于覆盖默认配置
        """
        # 加载默认配置
        self.config = self._get_default_config()
        # 如果用户提供了自定义配置，则合并
        if config:
            self.config.update(config)
        
        # 初始化日志系统
        self._setup_logging()
        
        # ============================================
        # 初始化状态变量
        # ============================================
        self.historical_phase: Optional[str] = None  # 记录上一次的 phase 值
        self.execution_count = 0                      # 记录执行次数
        self.max_executions = 800                     # 最大执行次数（800次后停止）
        self.is_ui_clicking = False                   # UI点击操作状态标记
        
        # ============================================
        # 【可自定义区域 1】智能体映射关系
        # 说明：phase 值到 agent 名称的映射
        # 修改建议：根据实际UI中的按钮名称进行调整
        # ============================================
        self.agent_mapping = {
            "review": "reviewer",
            "test": "test",
            "coding": "coding"
        }
        self.valid_phases = set(self.agent_mapping.keys())  # 有效的 phase 值集合
        
        # ============================================
        # 【可自定义区域 2】智能体屏幕坐标配置
        # 说明：各智能体在屏幕上的点击位置 (X坐标, Y坐标)
        # 使用方法：
        # 1. 运行 get_coordinates.py 获取目标UI元素坐标
        # 2. 将获取的坐标填入下方对应位置
        # 注意：坐标是相对于屏幕左上角的绝对坐标
        # ============================================
        self.agent_locations = {
            "reviewer": (230, 1110),
            "test": (230, 1160),
            "coding": (230, 1200)
        }
        
        # ============================================
        # 【可自定义区域 2.1】固定UI元素坐标
        # 说明：顺序点击操作中首先点击的固定UI元素
        # ============================================
        self.fixed_ui_location = (145, 1300)
        
    def _get_default_config(self) -> Dict[str, Any]:
        """
        获取默认配置
        返回：包含默认配置的字典
        """
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # ============================================
        # 【可自定义区域 3】默认配置参数
        # 说明：脚本运行的核心参数配置
        # 参数说明：
        #   agent_state_path: agent_state.json 文件路径（相对路径，相对于脚本所在目录）
        #   read_interval: 读取文件的间隔时间（秒）
        #   retry_interval: 文件读取失败时的重试间隔（秒）
        #   mouse_duration: 鼠标移动的持续时间（秒），值越大移动越慢
        #   click_delay: 鼠标移动到目标位置后等待多久再点击（秒）
        #   script_change_wait_time: 脚本变化后的等待时间（秒）
        #   phase_change_wait_time: phase变化后的等待时间（秒）
        #   input_box_location: 输入框UI元素坐标
        # ============================================
        return {
            "agent_state_path": os.path.join(script_dir, "agent_state.json"),
            "read_interval": 15,
            "retry_interval": 3,
            "mouse_duration": 0.5,
            "click_delay": 0.1,
            "script_change_wait_time": 10,
            "phase_change_wait_time": 60,
            "input_box_location": (80, 1400)
        }
    
    def _setup_logging(self):
        """
        配置日志系统
        设置日志格式和输出级别
        """
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def read_agent_state(self) -> Optional[Dict[str, Any]]:
        """
        读取 agent_state.json 文件
        返回：
            - 成功：返回解析后的 JSON 字典
            - 失败：返回 None，并记录错误日志
        """
        try:
            with open(self.config["agent_state_path"], 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.error(f"文件不存在: {self.config['agent_state_path']}")
        except json.JSONDecodeError:
            self.logger.error(f"JSON格式错误: {self.config['agent_state_path']}")
        except Exception as e:
            self.logger.error(f"读取文件失败: {e}")
        return None
    
    def wait_for_valid_agent_state(self) -> Dict[str, Any]:
        """
        持续等待直到读取到有效的 agent_state.json 文件
        返回：有效的状态字典
        """
        while True:
            state = self.read_agent_state()
            if state and "phase" in state:
                return state
            self.logger.warning(f"等待有效文件，{self.config['retry_interval']}秒后重试...")
            time.sleep(self.config["retry_interval"])
    
    def smooth_mouse_move(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int], duration: float = 0.5):
        """
        平滑移动鼠标从起点到终点
        实现缓动效果和随机抖动，模拟真实人类操作
        参数：
            start_pos: 起点坐标 (x, y)
            end_pos: 终点坐标 (x, y)
            duration: 移动持续时间（秒）
        """
        if not pyautogui:
            return
        
        start_x, start_y = start_pos
        end_x, end_y = end_pos
        
        # ============================================
        # 【可自定义区域 4】鼠标移动步数
        # 说明：鼠标移动过程中的采样点数
        # 默认值：duration * 60（约60fps）
        # 修改建议：值越大移动越平滑，但性能消耗越高
        # ============================================
        steps = int(duration * 60)
        
        for i in range(steps + 1):
            progress = i / steps
            
            # ============================================
            # 【可自定义区域 5】缓动函数
            # 说明：控制鼠标移动的加速度曲线
            # 当前算法：t = progress² * (3 - 2*progress) （平滑S型曲线）
            # 其他可选算法：
            #   线性移动：t = progress
            #   快速开始慢速结束：t = progress ** 0.5
            #   慢速开始快速结束：t = progress ** 2
            # ============================================
            t = progress * progress * (3 - 2 * progress)
            
            # 计算当前位置
            current_x = start_x + (end_x - start_x) * t
            current_y = start_y + (end_y - start_y) * t
            
            # ============================================
            # 【可自定义区域 6】鼠标随机抖动范围
            # 说明：模拟人类操作的不精确性，在每个移动点添加随机偏移
            # 参数说明：
            #   offset_x: X轴方向的抖动范围（像素）
            #   offset_y: Y轴方向的抖动范围（像素）
            # 修改建议：
            #   - 0 = 无抖动（精确移动）
            #   - ±1-3 = 轻微抖动（自然效果）
            #   - ±5+ = 明显抖动
            # ============================================
            offset_x = random.uniform(-2, 2)
            offset_y = random.uniform(-2, 2)
            
            # 移动鼠标到当前位置（加上抖动）
            pyautogui.moveTo(current_x + offset_x, current_y + offset_y)
            # 等待一小段时间，保持平滑
            time.sleep(duration / steps)
    
    def click_at_position(self, x: int, y: int, description: str = "UI元素") -> bool:
        """
        在指定坐标位置执行点击操作
        参数：
            x: 目标 X 坐标
            y: 目标 Y 坐标
            description: 元素描述（用于日志输出）
        返回：
            True: 点击成功
            False: 点击失败
        """
        try:
            self.logger.info(f"定位 {description}...")
            
            if pyautogui:
                # 获取当前鼠标位置
                current_pos = pyautogui.position()
                self.logger.info(f"当前鼠标位置: {current_pos}")
                self.logger.info(f"目标位置: ({x}, {y})")
                
                # 平滑移动到目标位置
                self.smooth_mouse_move(current_pos, (x, y), self.config["mouse_duration"])
                
                # 等待一小段时间
                time.sleep(self.config["click_delay"])
                
                # 执行点击
                pyautogui.click(x, y)
                
                self.logger.info(f"点击 {description} 成功")
                return True
            else:
                # pyautogui 未安装，使用模拟模式
                self.logger.warning("pyautogui 未安装，仅模拟点击操作")
                time.sleep(0.5)
                self.logger.info(f"点击 {description}")
                return True
                
        except Exception as e:
            self.logger.error(f"点击 {description} 失败: {e}")
            return False
    
    def click_agent(self, agent_name: str) -> bool:
        """
        点击指定的智能体按钮
        参数：
            agent_name: 智能体名称（如 "reviewer", "test", "coding"）
        返回：
            True: 点击成功
            False: 点击失败
        """
        try:
            self.logger.info(f"定位 {agent_name} 智能体UI元素...")
            
            # 检查是否有该智能体的坐标配置
            if agent_name not in self.agent_locations:
                self.logger.error(f"未找到 {agent_name} 智能体的坐标配置")
                return False
            
            # 获取目标坐标
            target_x, target_y = self.agent_locations[agent_name]
            
            if pyautogui:
                # 获取当前鼠标位置
                current_pos = pyautogui.position()
                self.logger.info(f"当前鼠标位置: {current_pos}")
                self.logger.info(f"目标位置: ({target_x}, {target_y})")
                
                # 平滑移动到目标位置
                self.smooth_mouse_move(current_pos, (target_x, target_y), self.config["mouse_duration"])
                
                # 等待一小段时间
                time.sleep(self.config["click_delay"])
                
                # 执行点击
                pyautogui.click(target_x, target_y)
                
                self.logger.info(f"点击 {agent_name} 智能体")
                return True
            else:
                # pyautogui 未安装，使用模拟模式
                self.logger.warning("pyautogui 未安装，仅模拟点击操作")
                time.sleep(0.5)
                self.logger.info(f"点击 {agent_name} 智能体")
                return True
                
        except Exception as e:
            self.logger.error(f"点击操作失败: {e}")
            return False
    
    def wait_for_script_change(self, script_path: str, wait_time: Optional[int] = None) -> bool:
        """
        等待脚本文件变化并执行后续操作
        参数：
            script_path: 要监测的脚本文件路径
            wait_time: 检测到变化后的等待时间（秒），默认使用配置中的值
        返回：
            True: 操作成功
            False: 操作失败
        """
        try:
            # 获取默认等待时间并验证
            if wait_time is None:
                wait_time = self.config.get("script_change_wait_time", 20)
            
            if not isinstance(wait_time, int) or wait_time <= 0:
                self.logger.error(f"无效的等待时间: {wait_time}，必须为正整数")
                return False
            
            # 记录初始文件修改时间
            if not os.path.exists(script_path):
                self.logger.error(f"文件不存在: {script_path}")
                return False
            
            initial_mtime = os.path.getmtime(script_path)
            self.logger.info(f"开始监测脚本文件变化: {script_path}")
            self.logger.info(f"初始修改时间: {initial_mtime}")
            self.logger.info(f"检测到变化后将等待 {wait_time} 秒")
            
            # 持续监测文件变化
            while True:
                try:
                    if not os.path.exists(script_path):
                        self.logger.error(f"文件不存在: {script_path}")
                        time.sleep(3)
                        continue
                    
                    current_mtime = os.path.getmtime(script_path)
                    if current_mtime != initial_mtime:
                        self.logger.info(f"检测到脚本文件变化！")
                        self.logger.info(f"新修改时间: {current_mtime}")
                        self.logger.info(f"等待开始时间: {time.strftime('%H:%M:%S')}")
                        
                        # 等待指定时间，分阶段记录进度
                        remaining_time = wait_time
                        while remaining_time > 0:
                            self.logger.info(f"等待中... 剩余时间: {remaining_time} 秒")
                            time.sleep(min(5, remaining_time))
                            remaining_time -= min(5, remaining_time)
                        
                        self.logger.info(f"等待结束时间: {time.strftime('%H:%M:%S')}")
                        self.logger.info(f"总共等待了 {wait_time} 秒")
                        
                        # 执行预设的鼠标移动操作序列
                        self.logger.info("执行鼠标移动操作序列...")
                        self._execute_mouse_sequence()
                        
                        return True
                    
                    # 短暂等待后继续监测
                    time.sleep(1)
                    
                except Exception as e:
                    self.logger.error(f"监测文件变化时出错: {e}")
                    time.sleep(3)
                    
        except Exception as e:
            self.logger.error(f"等待脚本变化失败: {e}")
            return False
    
    def _execute_mouse_sequence(self):
        """
        执行预设的鼠标移动操作序列
        """
        try:
            if not pyautogui:
                self.logger.warning("pyautogui 未安装，无法执行鼠标移动操作")
                return
            
            # 获取当前鼠标位置
            current_pos = pyautogui.position()
            self.logger.info(f"当前鼠标位置: {current_pos}")
            
            # 示例：移动到屏幕四个角落
            screen_width, screen_height = pyautogui.size()
            
            # 移动到左上角
            self.smooth_mouse_move(current_pos, (100, 100), duration=1)
            time.sleep(0.5)
            
            # 移动到右上角
            self.smooth_mouse_move((100, 100), (screen_width - 100, 100), duration=1)
            time.sleep(0.5)
            
            # 移动到右下角
            self.smooth_mouse_move((screen_width - 100, 100), (screen_width - 100, screen_height - 100), duration=1)
            time.sleep(0.5)
            
            # 移动到左下角
            self.smooth_mouse_move((screen_width - 100, screen_height - 100), (100, screen_height - 100), duration=1)
            time.sleep(0.5)
            
            # 返回原位置
            self.smooth_mouse_move((100, screen_height - 100), current_pos, duration=1)
            
            self.logger.info("鼠标移动操作序列执行完成")
            
        except Exception as e:
            self.logger.error(f"执行鼠标移动序列失败: {e}")
    
    def sequential_click_operation(self, agent_name: str) -> bool:
        """
        执行顺序点击操作
        流程：
            步骤1：读取 agent_state.json 文件
            步骤2：点击固定UI元素 (145, 1300)
            步骤3：点击指定的智能体按钮
        参数：
            agent_name: 要点击的智能体名称
        返回：
            True: 全部步骤成功
            False: 任意步骤失败
        """
        self.is_ui_clicking = True
        self.logger.info("=" * 60)
        self.logger.info("开始执行顺序点击操作")
        self.logger.info("=" * 60)
        
        try:
            # ============================================
            # 步骤1：读取指定文件内容
            # ============================================
            self.logger.info("步骤1：读取指定文件内容")
            state = self.read_agent_state()
            if not state:
                self.logger.error("文件读取失败，无法继续操作")
                self.is_ui_clicking = False
                return False
            self.logger.info(f"文件内容读取成功: {state}")
            
            # ============================================
            # 步骤2：点击固定UI元素
            # ============================================
            self.logger.info("\n步骤2：点击固定UI元素")
            fixed_x, fixed_y = self.fixed_ui_location
            step1_success = self.click_at_position(fixed_x, fixed_y, "固定UI元素")
            
            if not step1_success:
                self.logger.error("步骤2失败，终止操作")
                self.is_ui_clicking = False
                return False
            
            # ============================================
            # 步骤3：点击智能体UI元素
            # ============================================
            self.logger.info("\n步骤3：点击智能体UI元素")
            step2_success = self.click_agent(agent_name)
            
            if not step2_success:
                self.logger.error("步骤3失败，终止操作")
                self.is_ui_clicking = False
                return False
            
            # ============================================
            # 全部完成
            # ============================================
            self.logger.info("\n" + "=" * 60)
            self.logger.info("顺序点击操作全部完成")
            self.logger.info("=" * 60)
            self.is_ui_clicking = False
            return True
            
        except Exception as e:
            self.logger.error(f"顺序点击操作过程中发生异常: {e}")
            self.is_ui_clicking = False
            return False
    
    def initialize(self):
        """
        初始化脚本
        读取并记录初始 phase 值
        """
        state = self.wait_for_valid_agent_state()
        self.historical_phase = state["phase"]
        self.logger.info(f"已初始化，当前phase基准值：{self.historical_phase}")
    
    def wait_for_ui_click_completion(self) -> bool:
        """
        等待UI点击操作完成
        返回：
            True: UI点击已完成
            False: 等待超时
        """
        timeout = 30  # 最大等待时间（秒）
        start_time = time.time()
        
        self.logger.info("等待UI点击操作完成...")
        
        while time.time() - start_time < timeout:
            if not self.is_ui_clicking:
                self.logger.info("UI点击操作已完成")
                return True
            time.sleep(0.5)
        
        self.logger.error(f"等待UI点击完成超时（{timeout}秒）")
        return False
    
    def execute_input_operation(
        self,
        input_text: Optional[str] = None,
        input_location: Optional[Tuple[int, int]] = None,
        press_enter: bool = True
    ) -> Tuple[bool, Optional[str]]:
        """
        执行输入框操作流程
        参数：
            input_text: 要输入的文字，默认为"执行"
            input_location: 输入框UI元素坐标，默认使用配置中的值
            press_enter: 输入后是否按回车键，默认为True
        返回：
            (success, input_text): 元组，第一个元素表示操作是否成功，第二个元素返回实际输入的文字
        """
        try:
            # 设置默认输入文字
            if input_text is None:
                input_text = "执行"
            
            # 验证输入
            if not isinstance(input_text, str):
                self.logger.error(f"输入值必须是字符串类型，当前类型: {type(input_text)}")
                return False, None
            
            # 等待UI点击操作完成
            if not self.wait_for_ui_click_completion():
                self.logger.error("UI点击未完成，无法执行输入操作")
                return False, input_text
            
            # 获取输入框坐标
            if input_location is None:
                input_location = self.config.get("input_box_location", (300, 200))
            
            input_x, input_y = input_location
            self.logger.info(f"执行输入框操作，目标位置: ({input_x}, {input_y})")
            self.logger.info(f"准备输入文字: '{input_text}'")
            
            if not pyautogui:
                self.logger.warning("pyautogui 未安装，仅模拟输入操作")
                time.sleep(0.5)
                self.logger.info("模拟点击输入框")
                self.logger.info(f"模拟输入: '{input_text}'")
                if press_enter:
                    self.logger.info("模拟按下回车键")
                return True, input_text
            
            # 移动鼠标到输入框并点击
            current_pos = pyautogui.position()
            self.smooth_mouse_move(current_pos, (input_x, input_y), self.config["mouse_duration"])
            time.sleep(self.config["click_delay"])
            pyautogui.click(input_x, input_y)
            self.logger.info("点击输入框成功")
            
            # 输入文字 - 使用剪贴板方式处理中文更可靠
            try:
                import pyperclip
                pyperclip.copy(input_text)
                pyautogui.hotkey('ctrl', 'v')
                self.logger.info(f"通过剪贴板输入文字成功: '{input_text}'")
            except ImportError:
                # 如果没有pyperclip，尝试直接输入（英文没问题，中文可能有问题）
                self.logger.warning("pyperclip未安装，尝试直接输入")
                pyautogui.typewrite(input_text)
                self.logger.info(f"直接输入文字: '{input_text}'")
            except Exception as e:
                self.logger.error(f"输入文字失败: {e}")
                return False, input_text
            
            # 按下回车键
            if press_enter:
                pyautogui.press("enter")
                self.logger.info("按下回车键")
            
            self.logger.info("输入操作全部完成")
            return True, input_text
            
        except Exception as e:
            self.logger.error(f"执行输入操作失败: {e}")
            return False, None
    
    def run(self):
        """
        主运行循环
        持续监控文件变化并执行相应操作
        """
        self.initialize()
        
        # 循环执行，直到达到最大次数
        while self.execution_count < self.max_executions:
            self.execution_count += 1
            self.logger.info(f"执行第 {self.execution_count}/{self.max_executions} 次检测")
            
            # 读取当前状态
            state = self.read_agent_state()
            if not state or "phase" not in state:
                time.sleep(self.config["read_interval"])
                continue
            
            current_phase = state["phase"]
            
            # 检查 phase 是否变化
            if current_phase == self.historical_phase:
                self.logger.info("phase值未变更，跳过操作")
            else:
                self.logger.info(f"检测到phase变更：旧值{self.historical_phase} → 新值{current_phase}")
                
                # 等待指定时间
                wait_time = self.config.get("phase_change_wait_time", 20)
                self.logger.info(f"等待 {wait_time} 秒后执行后续操作...")
                self.logger.info(f"等待开始时间: {time.strftime('%H:%M:%S')}")
                
                # 分阶段等待，显示进度
                remaining = wait_time
                while remaining > 0:
                    self.logger.info(f"  等待中... 剩余时间: {remaining} 秒")
                    time.sleep(min(5, remaining))
                    remaining -= min(5, remaining)
                
                self.logger.info(f"等待结束时间: {time.strftime('%H:%M:%S')}")
                self.logger.info(f"总共等待了 {wait_time} 秒，开始执行操作")
                
                # 如果是有效的 phase 值
                if current_phase in self.valid_phases:
                    agent_name = self.agent_mapping[current_phase]
                    success = self.sequential_click_operation(agent_name)
                    if success:
                        self.logger.info(f"顺序点击操作成功")
                        self.historical_phase = current_phase
                        
                        # 执行输入操作
                        success, inputted_text = self.execute_input_operation()
                        if success:
                            self.logger.info(f"输入操作成功，输入内容: '{inputted_text}'")
                        else:
                            self.logger.error("输入操作失败")
                    else:
                        self.logger.warning(f"顺序点击操作失败，保持基准值不变")
                else:
                    self.logger.warning(f"无效phase值：{current_phase}，更新基准值但不执行点击")
                    self.historical_phase = current_phase
            
            # 等待下次检测
            if self.execution_count < self.max_executions:
                time.sleep(self.config["read_interval"])
        
        self.logger.info(f"已完成 {self.max_executions} 次检测，脚本自动停止")


# ============================================
# 程序入口
# ============================================
if __name__ == "__main__":
    # 创建监控器实例并运行
    monitor = AgentMonitor()
    
    # 示例1：使用等待函数监测脚本变化
    # script_path = os.path.abspath(__file__)
    # monitor.wait_for_script_change(script_path, wait_time=10)
    
    # 示例2：执行输入操作
    # monitor.execute_input_operation(input_location=(300, 200))
    
    # 运行主监控循环
    monitor.run()
