#!/usr/bin/env python3
"""
ToastKeys - 跨平台按键监控工具
在桌面半透明悬浮窗中显示当前按键
"""

import sys
import tkinter as tk
from pynput import keyboard

class ToastKeysWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ToastKeys")

        # 窗口设置
        self.root.attributes('-topmost', True)  # 置顶
        self.root.attributes('-alpha', 0.9)  # 半透明

        # macOS 特殊设置
        if sys.platform == 'darwin':
            try:
                # 移除窗口装饰
                self.root.wm_attributes('-transparent', True)
                self.root.config(bg='systemTransparent')
            except:
                pass

        self.root.overrideredirect(True)  # 无边框

        # 窗口大小和位置（屏幕中下方）
        window_width = 500
        window_height = 200
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = screen_height - window_height - 100
        self.root.geometry(f'{window_width}x{window_height}+{x}+{y}')

        # 背景框架（默认无边框）
        self.main_frame = tk.Frame(self.root, bg='#1a1a1a', bd=0, relief=tk.FLAT)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # 焦点状态
        self.has_focus = False
        self.mouse_inside = False

        # 标题栏
        self.title_bar = tk.Frame(self.main_frame, bg='#2d2d2d', height=30)
        self.title_bar.pack(fill=tk.X)

        title_label = tk.Label(
            self.title_bar,
            text="⌨️ ToastKeys",
            bg='#2d2d2d',
            fg='#00d4ff',
            font=('Arial', 11, 'bold')
        )
        title_label.pack(side=tk.LEFT, padx=10, pady=5)

        # 关闭按钮
        close_btn = tk.Button(
            self.title_bar,
            text="✕",
            bg='#2d2d2d',
            fg='#ff4444',
            font=('Arial', 14, 'bold'),
            bd=0,
            command=self.quit_app,
            cursor='hand2',
            activebackground='#3d3d3d',
            activeforeground='#ff6666'
        )
        close_btn.pack(side=tk.RIGHT, padx=10)

        # 按键显示区域
        self.display_frame = tk.Frame(self.main_frame, bg='#1a1a1a')
        self.display_frame.pack(fill=tk.BOTH, expand=True)

        # 当前按键显示标签
        self.key_label = tk.Label(
            self.display_frame,
            text="等待输入...",
            bg='#1a1a1a',
            fg='#888888',
            font=('Arial', 48, 'bold'),
            anchor='center'
        )
        self.key_label.pack(expand=True)

        # 拖动窗口
        self.title_bar.bind('<Button-1>', self.start_move)
        self.title_bar.bind('<B1-Motion>', self.do_move)
        title_label.bind('<Button-1>', self.start_move)
        title_label.bind('<B1-Motion>', self.do_move)

        # 焦点事件
        self.root.bind('<FocusIn>', self.on_focus_in)
        self.root.bind('<FocusOut>', self.on_focus_out)
        self.main_frame.bind('<Enter>', self.on_mouse_enter)
        self.main_frame.bind('<Leave>', self.on_mouse_leave)
        self.title_bar.bind('<Enter>', self.on_mouse_enter)
        self.display_frame.bind('<Enter>', self.on_mouse_enter)
        self.display_frame.bind('<Leave>', self.on_mouse_leave)

        # 修饰键状态
        self.modifiers = {
            'ctrl': False,
            'alt': False,
            'shift': False,
            'cmd': False
        }

        # 启动键盘监听
        self.listener = keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release
        )
        self.listener.start()

    def on_focus_in(self, event):
        """获得焦点时显示边框"""
        self.has_focus = True
        self.main_frame.config(bd=2, relief=tk.RAISED)

    def on_focus_out(self, event):
        """失去焦点时隐藏边框"""
        self.has_focus = False
        if not self.mouse_inside:
            self.main_frame.config(bd=0, relief=tk.FLAT)

    def on_mouse_enter(self, event):
        """鼠标进入时显示边框"""
        self.mouse_inside = True
        self.main_frame.config(bd=2, relief=tk.RAISED)

    def on_mouse_leave(self, event):
        """鼠标离开时隐藏边框（如果没有焦点）"""
        self.mouse_inside = False
        if not self.has_focus:
            self.main_frame.config(bd=0, relief=tk.FLAT)

    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")

    def get_key_type(self, key):
        """判断按键类型"""
        # 修饰键
        modifier_keys = [
            keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r,
            keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r,
            keyboard.Key.shift, keyboard.Key.shift_l, keyboard.Key.shift_r,
        ]
        # 添加可能存在的键
        for attr in ['alt_gr', 'cmd', 'cmd_l', 'cmd_r']:
            if hasattr(keyboard.Key, attr):
                modifier_keys.append(getattr(keyboard.Key, attr))

        if key in modifier_keys:
            return 'modifier'

        # 功能键列表
        function_keys = [
            keyboard.Key.f1, keyboard.Key.f2, keyboard.Key.f3, keyboard.Key.f4,
            keyboard.Key.f5, keyboard.Key.f6, keyboard.Key.f7, keyboard.Key.f8,
            keyboard.Key.f9, keyboard.Key.f10, keyboard.Key.f11, keyboard.Key.f12,
            keyboard.Key.esc, keyboard.Key.tab, keyboard.Key.caps_lock,
            keyboard.Key.enter, keyboard.Key.backspace, keyboard.Key.delete,
            keyboard.Key.home, keyboard.Key.end, keyboard.Key.page_up, keyboard.Key.page_down,
            keyboard.Key.up, keyboard.Key.down, keyboard.Key.left, keyboard.Key.right,
            keyboard.Key.space
        ]
        # 添加可能存在的功能键
        for attr in ['insert', 'pause', 'print_screen', 'scroll_lock', 'menu']:
            if hasattr(keyboard.Key, attr):
                function_keys.append(getattr(keyboard.Key, attr))

        if key in function_keys:
            return 'function'

        # 字符键
        try:
            if hasattr(key, 'char') and key.char:
                # 数字键
                if key.char.isdigit():
                    return 'number'
                # 字母键
                elif key.char.isalpha():
                    return 'letter'
                # 其他字符
                else:
                    return 'symbol'
        except AttributeError:
            pass

        return 'other'

    def get_key_name(self, key):
        """获取按键名称"""
        try:
            if hasattr(key, 'char') and key.char:
                return key.char
            else:
                name = str(key).replace('Key.', '')
                # 美化特殊键名
                name_map = {
                    'ctrl_l': 'Ctrl', 'ctrl_r': 'Ctrl',
                    'alt_l': 'Alt', 'alt_r': 'Alt',
                    'shift_l': 'Shift', 'shift_r': 'Shift',
                    'cmd_l': 'Cmd', 'cmd_r': 'Cmd',
                    'caps_lock': 'Caps', 'enter': '↵',
                    'backspace': '⌫', 'delete': 'Del',
                    'tab': '⇥', 'esc': 'Esc',
                    'space': 'Space', 'up': '↑',
                    'down': '↓', 'left': '←', 'right': '→'
                }
                return name_map.get(name, name.upper())
        except AttributeError:
            return str(key)

    def update_modifiers(self, key, pressed):
        """更新修饰键状态"""
        if key in [keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r]:
            self.modifiers['ctrl'] = pressed
        elif key in [keyboard.Key.alt, keyboard.Key.alt_l, keyboard.Key.alt_r, keyboard.Key.alt_gr]:
            self.modifiers['alt'] = pressed
        elif key in [keyboard.Key.shift, keyboard.Key.shift_l, keyboard.Key.shift_r]:
            self.modifiers['shift'] = pressed
        elif key in [keyboard.Key.cmd, keyboard.Key.cmd_l, keyboard.Key.cmd_r]:
            self.modifiers['cmd'] = pressed

    def get_active_modifiers(self):
        """获取当前激活的修饰键列表"""
        active = []
        if self.modifiers['ctrl']:
            active.append('Ctrl')
        if self.modifiers['alt']:
            active.append('Alt')
        if self.modifiers['shift']:
            active.append('Shift')
        if self.modifiers['cmd']:
            active.append('Cmd' if sys.platform == 'darwin' else 'Win')
        return active

    def get_key_style(self, key_type, is_combo=False):
        """根据按键类型返回显示样式"""
        if is_combo:
            # 组合键 - 黄色文字 + 红色背景
            return {
                'fg': '#ffff00',
                'bg': '#cc0000',
                'font': ('Arial', 42, 'bold')
            }

        styles = {
            'modifier': {  # 控制键 - 橙色
                'fg': '#ff8800',
                'bg': '#1a1a1a',
                'font': ('Arial', 40, 'bold')
            },
            'number': {  # 数字键 - 青色
                'fg': '#00d4ff',
                'bg': '#1a1a1a',
                'font': ('Arial', 52, 'bold')
            },
            'letter': {  # 字母键 - 绿色
                'fg': '#00ff88',
                'bg': '#1a1a1a',
                'font': ('Arial', 52, 'bold')
            },
            'function': {  # 功能键 - 紫色
                'fg': '#bb88ff',
                'bg': '#1a1a1a',
                'font': ('Arial', 36, 'bold')
            },
            'symbol': {  # 符号键 - 白色
                'fg': '#ffffff',
                'bg': '#1a1a1a',
                'font': ('Arial', 48, 'bold')
            },
            'other': {  # 其他 - 灰色
                'fg': '#888888',
                'bg': '#1a1a1a',
                'font': ('Arial', 40)
            }
        }
        return styles.get(key_type, styles['other'])

    def update_display(self, key_text, key_type, is_combo=False):
        """更新显示"""
        style = self.get_key_style(key_type, is_combo)

        # 如果文字太长，自动调整字体大小
        text_length = len(key_text)
        font_size = style['font'][1]

        if text_length > 20:
            font_size = 28
        elif text_length > 15:
            font_size = 32
        elif text_length > 10:
            font_size = 36

        self.key_label.config(
            text=key_text,
            fg=style['fg'],
            bg=style['bg'],
            font=(style['font'][0], font_size, style['font'][2] if len(style['font']) > 2 else 'normal')
        )

    def show_help(self):
        """显示帮助文档"""
        help_window = tk.Toplevel(self.root)
        help_window.title("ToastKeys - 帮助文档")
        help_window.geometry("650x600")
        help_window.attributes('-topmost', True)
        help_window.configure(bg='#1a1a1a')

        # 创建滚动容器
        canvas = tk.Canvas(help_window, bg='#1a1a1a', highlightthickness=0)
        scrollbar = tk.Scrollbar(help_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#1a1a1a')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # 主容器
        main_container = tk.Frame(scrollable_frame, bg='#1a1a1a')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 标题
        title_label = tk.Label(
            main_container,
            text="ToastKeys - 跨平台按键监控工具",
            bg='#1a1a1a',
            fg='#00d4ff',
            font=('Arial', 16, 'bold')
        )
        title_label.pack(pady=(0, 20))

        # 按键颜色说明标题
        color_title = tk.Label(
            main_container,
            text="【按键颜色说明】",
            bg='#1a1a1a',
            fg='#ffffff',
            font=('Arial', 13, 'bold')
        )
        color_title.pack(anchor='w', pady=(0, 10))

        # 颜色示例
        examples = [
            ("字母键 (a-z)", "#00ff88", "#1a1a1a", "A"),
            ("数字键 (0-9)", "#00d4ff", "#1a1a1a", "1"),
            ("功能键 (F1-F12, ESC等)", "#bb88ff", "#1a1a1a", "F1"),
            ("控制键 (Ctrl, Alt, Shift)", "#ff8800", "#1a1a1a", "Ctrl"),
            ("符号键 (!@#$%等)", "#ffffff", "#1a1a1a", "@"),
            ("组合键 (Ctrl+C等)", "#ffff00", "#cc0000", "Ctrl+C"),
        ]

        for desc, fg, bg, example in examples:
            row = tk.Frame(main_container, bg='#1a1a1a')
            row.pack(fill=tk.X, pady=5)

            # 描述
            desc_label = tk.Label(
                row,
                text=f"• {desc}",
                bg='#1a1a1a',
                fg='#cccccc',
                font=('Arial', 11),
                width=30,
                anchor='w'
            )
            desc_label.pack(side=tk.LEFT)

            # 示例
            example_label = tk.Label(
                row,
                text=example,
                bg=bg,
                fg=fg,
                font=('Arial', 14, 'bold'),
                padx=15,
                pady=5
            )
            example_label.pack(side=tk.LEFT, padx=10)

        # 使用说明
        usage_title = tk.Label(
            main_container,
            text="\n【使用说明】",
            bg='#1a1a1a',
            fg='#ffffff',
            font=('Arial', 13, 'bold')
        )
        usage_title.pack(anchor='w', pady=(10, 5))

        usage_text = """• 窗口默认显示在屏幕中下方
• 鼠标悬停或获得焦点时显示边框
• 可以拖动标题栏移动窗口位置
• 按 F1 显示此帮助文档
• 点击右上角 ✕ 关闭程序"""

        usage_label = tk.Label(
            main_container,
            text=usage_text,
            bg='#1a1a1a',
            fg='#cccccc',
            font=('Arial', 11),
            justify=tk.LEFT
        )
        usage_label.pack(anchor='w')

        # GitHub 仓库
        github_title = tk.Label(
            main_container,
            text="\n【GitHub 仓库】",
            bg='#1a1a1a',
            fg='#ffffff',
            font=('Arial', 13, 'bold')
        )
        github_title.pack(anchor='w', pady=(10, 5))

        github_link = tk.Label(
            main_container,
            text="https://github.com/build-your-own-x-with-ai/ToastKeys",
            bg='#1a1a1a',
            fg='#00d4ff',
            font=('Arial', 11, 'underline'),
            cursor='hand2'
        )
        github_link.pack(anchor='w')

        # 点击打开链接
        def open_github(event):
            import webbrowser
            webbrowser.open("https://github.com/build-your-own-x-with-ai/ToastKeys")

        github_link.bind('<Button-1>', open_github)

        # 作者信息
        author_label = tk.Label(
            main_container,
            text="\n作者：AI开发日志  |  版本：v1.0",
            bg='#1a1a1a',
            fg='#888888',
            font=('Arial', 10)
        )
        author_label.pack(pady=(10, 0))

        # 关闭按钮
        close_btn = tk.Button(
            main_container,
            text="关闭",
            command=help_window.destroy,
            bg='#2d2d2d',
            fg='#00d4ff',
            font=('Arial', 12, 'bold'),
            cursor='hand2',
            padx=30,
            pady=8,
            bd=0,
            activebackground='#3d3d3d',
            activeforeground='#00ffff'
        )
        close_btn.pack(pady=(20, 0))

        # 布局滚动条和画布
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 鼠标滚轮支持
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")

        canvas.bind_all("<MouseWheel>", on_mousewheel)

    def on_press(self, key):
        """按键按下事件"""
        self.update_modifiers(key, True)

        # F1 显示帮助
        if key == keyboard.Key.f1:
            self.root.after(0, self.show_help)
            return

        key_type = self.get_key_type(key)
        key_name = self.get_key_name(key)
        active_mods = self.get_active_modifiers()

        # 如果只是修饰键本身，显示修饰键
        if key_type == 'modifier':
            self.root.after(0, lambda: self.update_display(key_name, 'modifier', False))
            return

        # 检查是否为组合键
        if active_mods:
            combo = ' + '.join(active_mods + [key_name])
            self.root.after(0, lambda: self.update_display(combo, key_type, True))
        else:
            self.root.after(0, lambda: self.update_display(key_name, key_type, False))

    def on_release(self, key):
        """按键释放事件"""
        self.update_modifiers(key, False)

    def quit_app(self):
        """退出应用"""
        self.listener.stop()
        self.root.quit()

    def run(self):
        """运行应用"""
        self.root.mainloop()

def main():
    app = ToastKeysWindow()
    app.run()

if __name__ == "__main__":
    main()
