"""
TwentyFourSolver — Tkinter 图形界面

提供可视化的24点挑战界面：
  - 扑克牌风格数字显示
  - 表达式输入与实时验证
  - 提示系统与全部求解
  - 计分统计面板
"""

import sys
import os
import time
import tkinter as tk
from tkinter import ttk, messagebox

sys.path.insert(0, os.path.dirname(__file__))
from solver import (
    solve_24, get_one_solution,
    validate_user_solution, generate_puzzle
)


# ========== 颜色与样式常量 ==========

CARD_BG = '#1a5276'          # 扑克牌背景
CARD_FG = '#ffffff'          # 扑克牌文字
BG_COLOR = '#f0f4f8'         # 主背景
ACCENT = '#2980b9'           # 强调色
SUCCESS_BG = '#27ae60'
ERROR_BG = '#e74c3c'
HINT_BG = '#f39c12'
TEXT_DARK = '#2c3e50'
TEXT_LIGHT = '#7f8c8d'
FONT_TITLE = ('Helvetica', 18, 'bold')
FONT_CARD = ('Helvetica', 32, 'bold')
FONT_NORMAL = ('Helvetica', 13)
FONT_SMALL = ('Helvetica', 11)
FONT_BIG = ('Helvetica', 20, 'bold')


class TwentyFourGUI:
    """24点游戏主窗口"""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("24点挑战赛 — TwentyFourSolver")
        self.root.geometry("600x700")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        # 游戏状态
        self.difficulty = tk.StringVar(value='medium')
        self.puzzle = generate_puzzle('medium')
        self.puzzle_start_time = time.time()
        self.stats = {
            'total': 0, 'solved': 0, 'skipped': 0,
            'hints_used': 0, 'total_time': 0.0,
        }

        # 定时器 ID
        self._timer_id = None

        self._build_ui()
        self._update_display()
        self._start_timer()

    # ========== 界面构建 ==========

    def _build_ui(self):
        """构建完整界面"""
        # 顶部标题栏
        self._build_header()

        # 分隔线
        ttk.Separator(self.root, orient='horizontal').pack(fill='x', padx=20)

        # 扑克牌显示区
        self._build_card_area()

        # 输入区
        self._build_input_area()

        # 反馈区
        self._build_feedback_area()

        # 控制按钮区
        self._build_control_area()

        # 统计面板
        self._build_stats_panel()

    def _build_header(self):
        """顶部标题栏与难度选择"""
        header = tk.Frame(self.root, bg=BG_COLOR)
        header.pack(fill='x', padx=20, pady=(15, 5))

        tk.Label(
            header, text='🃏 24点挑战赛',
            font=FONT_TITLE, bg=BG_COLOR, fg=TEXT_DARK
        ).pack(side='left')

        # 难度选择
        diff_frame = tk.Frame(header, bg=BG_COLOR)
        diff_frame.pack(side='right')

        tk.Label(diff_frame, text='难度:', font=FONT_SMALL,
                 bg=BG_COLOR, fg=TEXT_LIGHT).pack(side='left', padx=(0, 5))

        for text, value in [('简单', 'easy'), ('中等', 'medium'), ('困难', 'hard')]:
            tk.Radiobutton(
                diff_frame, text=text, value=value, variable=self.difficulty,
                font=FONT_SMALL, bg=BG_COLOR,
                command=self._on_difficulty_change
            ).pack(side='left', padx=2)

    def _build_card_area(self):
        """扑克牌数字显示区"""
        self.card_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.card_frame.pack(fill='x', padx=40, pady=15)

        self.card_labels = []
        for i in range(4):
            card = tk.Label(
                self.card_frame,
                text='0',
                font=FONT_CARD,
                bg=CARD_BG, fg=CARD_FG,
                width=4, height=2,
                relief='raised', borderwidth=3,
            )
            card.pack(side='left', padx=10, expand=True)
            self.card_labels.append(card)

        # 下面的数字提示
        self.card_hint_label = tk.Label(
            self.card_frame,
            text='',
            font=FONT_SMALL,
            bg=BG_COLOR, fg=TEXT_LIGHT,
        )
        self.card_hint_label.pack(pady=(10, 0))

    def _build_input_area(self):
        """表达式输入区"""
        input_frame = tk.Frame(self.root, bg=BG_COLOR)
        input_frame.pack(fill='x', padx=40, pady=10)

        tk.Label(
            input_frame, text='输入表达式：',
            font=FONT_NORMAL, bg=BG_COLOR, fg=TEXT_DARK
        ).pack(anchor='w')

        entry_frame = tk.Frame(input_frame, bg=BG_COLOR)
        entry_frame.pack(fill='x', pady=(5, 0))

        self.expression_var = tk.StringVar()
        self.entry = tk.Entry(
            entry_frame,
            textvariable=self.expression_var,
            font=('Courier', 16),
            bg='white', fg=TEXT_DARK,
            relief='solid', borderwidth=1,
        )
        self.entry.pack(side='left', fill='x', expand=True, ipady=6)
        self.entry.bind('<Return>', lambda e: self._on_submit())
        self.entry.focus_set()

        self.submit_btn = tk.Button(
            entry_frame,
            text='提交',
            font=FONT_NORMAL,
            bg=ACCENT, fg='white',
            activebackground='#2471a3',
            relief='flat', borderwidth=0,
            padx=20, pady=6,
            command=self._on_submit,
        )
        self.submit_btn.pack(side='left', padx=(10, 0))

    def _build_feedback_area(self):
        """反馈信息区"""
        self.feedback_var = tk.StringVar(value='输入表达式并提交，如 (1+2+3)*4')
        self.feedback_label = tk.Label(
            self.root,
            textvariable=self.feedback_var,
            font=FONT_SMALL,
            bg=BG_COLOR, fg=TEXT_LIGHT,
            wraplength=500,
            justify='center',
        )
        self.feedback_label.pack(fill='x', padx=40, pady=(0, 5))

    def _build_control_area(self):
        """控制按钮区"""
        control = tk.Frame(self.root, bg=BG_COLOR)
        control.pack(fill='x', padx=40, pady=10)

        btn_style = {
            'font': FONT_SMALL,
            'relief': 'flat',
            'borderwidth': 0,
            'padx': 15, 'pady': 6,
        }

        tk.Button(
            control, text='💡 提示 (-1分)',
            bg=HINT_BG, fg='white', activebackground='#d68910',
            command=self._on_hint, **btn_style
        ).pack(side='left', padx=(0, 5))

        tk.Button(
            control, text='📋 全部解',
            bg='#8e44ad', fg='white', activebackground='#7d3c98',
            command=self._on_show_all, **btn_style
        ).pack(side='left', padx=5)

        tk.Button(
            control, text='⏭ 跳过',
            bg='#7f8c8d', fg='white', activebackground='#6c7a7a',
            command=self._on_skip, **btn_style
        ).pack(side='left', padx=5)

        tk.Button(
            control, text='🔄 新题',
            bg=ACCENT, fg='white', activebackground='#2471a3',
            command=self._on_new_puzzle, **btn_style
        ).pack(side='right', padx=(5, 0))

    def _build_stats_panel(self):
        """统计信息面板"""
        ttk.Separator(self.root, orient='horizontal').pack(fill='x', padx=20)

        stats_frame = tk.Frame(self.root, bg='white', relief='solid', borderwidth=1)
        stats_frame.pack(fill='x', padx=40, pady=10, ipady=8)

        # 左列
        left = tk.Frame(stats_frame, bg='white')
        left.pack(side='left', fill='x', expand=True, padx=15, pady=5)

        self.timer_var = tk.StringVar(value='⏱ 00:00')
        tk.Label(left, textvariable=self.timer_var,
                 font=FONT_BIG, bg='white', fg=TEXT_DARK).pack(anchor='w')
        tk.Label(left, text='当前用时',
                 font=FONT_SMALL, bg='white', fg=TEXT_LIGHT).pack(anchor='w')

        # 右列
        right = tk.Frame(stats_frame, bg='white')
        right.pack(side='right', fill='x', expand=True, padx=15, pady=5)

        self.score_text = tk.StringVar(value='答题: 0/0')
        tk.Label(right, textvariable=self.score_text,
                 font=FONT_NORMAL, bg='white', fg=TEXT_DARK).pack(anchor='e')

        self.rating_var = tk.StringVar(value='🌱 热身中')
        tk.Label(right, textvariable=self.rating_var,
                 font=FONT_SMALL, bg='white', fg=TEXT_LIGHT).pack(anchor='e')

    # ========== 事件处理 ==========

    def _on_submit(self):
        """提交用户表达式"""
        expr = self.expression_var.get().strip()
        if not expr:
            self._set_feedback('请输入表达式！', 'error')
            return

        elapsed = time.time() - self.puzzle_start_time
        valid, msg = validate_user_solution(expr, self.puzzle)

        if valid:
            self.stats['total'] += 1
            self.stats['solved'] += 1
            self.stats['total_time'] += elapsed
            self._set_feedback(f'✅ {msg}  |  用时: {elapsed:.1f}秒', 'success')
            self._update_stats()
            # 自动出新题
            self.root.after(800, self._new_puzzle)
        else:
            self._set_feedback(f'❌ {msg}', 'error')
            # 震动效果（简短闪烁）
            self._shake_entry()

    def _on_hint(self):
        """显示提示"""
        sol = get_one_solution(self.puzzle)
        if sol:
            self.stats['hints_used'] += 1
            self._set_feedback(f'💡 提示: {sol} = 24', 'hint')
        else:
            self._set_feedback('😞 本题无解！建议跳过', 'error')

    def _on_show_all(self):
        """显示所有解"""
        solutions = solve_24(self.puzzle)
        if not solutions:
            messagebox.showinfo('全部解', '本题无解！')
            return

        text = f'共找到 {len(solutions)} 个解：\n\n'
        for i, sol in enumerate(solutions[:15], 1):
            text += f'{i}. {sol}\n'
        if len(solutions) > 15:
            text += f'\n... 还有 {len(solutions) - 15} 个解'
        messagebox.showinfo('所有解答', text)

    def _on_skip(self):
        """跳过当前题目"""
        elapsed = time.time() - self.puzzle_start_time
        self.stats['total'] += 1
        self.stats['skipped'] += 1
        self.stats['total_time'] += elapsed
        self._update_stats()

        sol = get_one_solution(self.puzzle)
        if sol:
            self._set_feedback(f'⏭ 已跳过。答案: {sol}', 'hint')
        else:
            self._set_feedback('⏭ 已跳过。本题无解！', 'hint')

        self.root.after(1000, self._new_puzzle)

    def _on_new_puzzle(self):
        """出新题"""
        self._new_puzzle()

    def _on_difficulty_change(self):
        """难度变更"""
        self._new_puzzle()

    # ========== 内部逻辑 ==========

    def _new_puzzle(self):
        """生成新题目并刷新界面"""
        self.puzzle = generate_puzzle(self.difficulty.get())
        self.puzzle_start_time = time.time()
        self.expression_var.set('')
        self._update_display()
        self._set_feedback('输入表达式并提交，如 (1+2+3)*4', 'normal')
        self.entry.focus_set()

    def _update_display(self):
        """更新数字卡片显示"""
        for i, num in enumerate(self.puzzle):
            self.card_labels[i].config(text=str(num))
        self.card_hint_label.config(
            text=f"数字: {', '.join(map(str, self.puzzle))}"
        )

    def _set_feedback(self, msg: str, level: str = 'normal'):
        """
        设置反馈信息。

        level: 'normal' | 'success' | 'error' | 'hint'
        """
        colors = {
            'normal': TEXT_LIGHT,
            'success': SUCCESS_BG,
            'error': ERROR_BG,
            'hint': HINT_BG,
        }
        self.feedback_var.set(msg)
        self.feedback_label.config(fg=colors.get(level, TEXT_LIGHT))

    def _shake_entry(self):
        """输入框错误时的简短闪烁效果"""
        original_bg = 'white'
        self.entry.config(bg='#fadbd8')  # 浅红
        self.root.after(300, lambda: self.entry.config(bg=original_bg))

    def _update_stats(self):
        """更新统计信息"""
        self.score_text.set(
            f'答题: {self.stats["solved"]}/{self.stats["total"]}'
            f'  |  提示: {self.stats["hints_used"]}次'
        )
        if self.stats['total'] > 0:
            rate = self.stats['solved'] / self.stats['total'] * 100
            if rate >= 80:
                rating = '🏆 大师'
            elif rate >= 50:
                rating = '⭐ 高手'
            elif rate >= 30:
                rating = '👍 入门'
            else:
                rating = '🌱 加油'
            self.rating_var.set(f'{rating}  |  正确率 {rate:.0f}%')

    def _start_timer(self):
        """启动定时器"""
        self._update_timer()

    def _update_timer(self):
        """更新计时器显示（每秒更新一次）"""
        if self.puzzle_start_time:
            elapsed = int(time.time() - self.puzzle_start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            self.timer_var.set(f'⏱ {minutes:02d}:{seconds:02d}')
        self._timer_id = self.root.after(1000, self._update_timer)

    def on_close(self):
        """窗口关闭时的清理"""
        if self._timer_id:
            self.root.after_cancel(self._timer_id)
        self.root.destroy()


def main():
    """启动 GUI"""
    root = tk.Tk()
    app = TwentyFourGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)

    # 居中窗口
    root.update_idletasks()
    w = root.winfo_width()
    h = root.winfo_height()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    root.geometry(f'+{x}+{y}')

    root.mainloop()


if __name__ == '__main__':
    main()
