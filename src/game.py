"""
TwentyFourSolver — 交互式CLI挑战模式

支持功能：
  - 随机出题（easy / medium / hard 三个难度）
  - 玩家输入表达式作答
  - 自动计时
  - 提示系统（可消耗提示查看答案）
  - 得分统计（正确率、用时、提示使用）
  - 跳过/新题/退出
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(__file__))

from solver import (
    solve_24, get_one_solution,
    validate_user_solution, generate_puzzle
)


# ========== 终端颜色（跨平台兼容） ==========

class Colors:
    """ANSI 颜色代码，用于美化终端输出"""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

    @staticmethod
    def disable():
        """无颜色模式（重定向到文件时使用）"""
        for attr in dir(Colors):
            if not attr.startswith('_') and attr != 'disable':
                setattr(Colors, attr, '')


# 自动检测是否支持颜色
if not sys.stdout.isatty():
    Colors.disable()


def print_banner():
    """打印游戏横幅"""
    print(Colors.BOLD + Colors.CYAN)
    print(r"""
   ╔══════════════════════════════════════╗
   ║        🃏 24 点挑战赛 🃏             ║
   ║    用给定的 4 个数字算出 24！        ║
   ║  支持 + - × ÷ 和括号，每数用一次     ║
   ╚══════════════════════════════════════╝
    """ + Colors.RESET)


def print_help():
    """打印帮助信息"""
    print(Colors.YELLOW)
    print("""
  ┌─────────────────────────────────────────────┐
  │  游戏规则：                                  │
  │  使用给出的 4 个数字，通过 + - * / 和括号，  │
  │  组合成一个表达式，使其结果恰好等于 24。      │
  │  每个数字必须且只能使用一次。                 │
  │                                             │
  │  操作命令：                                  │
  │    /help    — 显示此帮助                     │
  │    /hint    — 查看提示（一个解）              │
  │    /solve   — 显示所有解                     │
  │    /skip    — 跳过当前题目                   │
  │    /stats   — 显示得分统计                   │
  │    /quit    — 退出游戏                       │
  └─────────────────────────────────────────────┘
    """ + Colors.RESET)


def format_puzzle(nums):
    """格式化显示题目数字（扑克牌风格）"""
    card_strs = []
    for n in nums:
        if n == 1:
            rank = 'A'
        elif n == 11:
            rank = 'J'
        elif n == 12:
            rank = 'Q'
        elif n == 13:
            rank = 'K'
        else:
            rank = str(n)
        card_strs.append(f"[{rank}]")
    return ' '.join(card_strs)


def input_expression(nums):
    """获取用户输入的表达式"""
    print()
    print(Colors.BOLD + "🎯 题目：" + Colors.RESET +
          f" {format_puzzle(nums)}   (数字: {', '.join(map(str, nums))})")
    print(Colors.CYAN + "输入表达式" + Colors.RESET +
          "（如 (1+2+3)*4），输入 / 开头的命令获取更多功能：")
    try:
        user_input = input(">>> ").strip()
    except (EOFError, KeyboardInterrupt):
        return '/quit'
    return user_input


def play_game():
    """主游戏循环"""
    print_banner()
    print_help()

    # 选择难度
    print(Colors.BOLD + "\n选择难度：" + Colors.RESET)
    print("  [1] 简单 — 保证有解且解较多（至少3个解）")
    print("  [2] 中等 — 保证有解")
    print("  [3] 困难 — 不一定有解！")
    while True:
        choice = input("请选择 (1/2/3，默认2): ").strip()
        if choice == '':
            choice = '2'
        if choice in ('1', '2', '3'):
            break
        print(Colors.RED + "请输入 1、2 或 3" + Colors.RESET)

    difficulty = {'1': 'easy', '2': 'medium', '3': 'hard'}[choice]
    diff_names = {'easy': '简单', 'medium': '中等', 'hard': '困难'}
    print(f"{Colors.GREEN}已选择：{diff_names[difficulty]} 难度{Colors.RESET}")

    # 游戏状态
    stats = {
        'total': 0,
        'solved': 0,
        'skipped': 0,
        'hints_used': 0,
        'total_time': 0.0,
    }

    current_puzzle = generate_puzzle(difficulty)
    puzzle_start_time = time.time()

    while True:
        user_input = input_expression(current_puzzle)

        # 处理命令
        if user_input.startswith('/'):
            cmd = user_input.lower().split()[0]

            if cmd == '/quit':
                print(Colors.YELLOW + "\n👋 再见！" + Colors.RESET)
                break

            elif cmd == '/help':
                print_help()

            elif cmd == '/hint':
                sol = get_one_solution(current_puzzle)
                if sol:
                    stats['hints_used'] += 1
                    print(Colors.MAGENTA + f"💡 提示：{sol} = 24" + Colors.RESET)
                else:
                    print(Colors.RED + "😞 本题无解！试试 /skip 换一题" + Colors.RESET)

            elif cmd == '/solve':
                solutions = solve_24(current_puzzle)
                if solutions:
                    print(Colors.MAGENTA + f"📋 共 {len(solutions)} 个解：" + Colors.RESET)
                    for i, sol in enumerate(solutions[:10], 1):
                        print(f"    {i}. {sol}")
                    if len(solutions) > 10:
                        print(f"    ... 还有 {len(solutions) - 10} 个解")
                else:
                    print(Colors.RED + "😞 本题无解！" + Colors.RESET)

            elif cmd == '/skip':
                elapsed = time.time() - puzzle_start_time
                stats['total'] += 1
                stats['skipped'] += 1
                stats['total_time'] += elapsed
                sol = get_one_solution(current_puzzle)
                if sol:
                    print(Colors.YELLOW + f"⏭  跳过。本题的一个解：{sol}" + Colors.RESET)
                else:
                    print(Colors.YELLOW + "⏭  跳过。本题无解！" + Colors.RESET)
                current_puzzle = generate_puzzle(difficulty)
                puzzle_start_time = time.time()

            elif cmd == '/stats':
                print_stats(stats)

            else:
                print(Colors.RED + f"未知命令：{cmd}。输入 /help 查看帮助" + Colors.RESET)

        elif user_input == '':
            continue  # 空输入忽略

        else:
            # 尝试验证解答
            elapsed = time.time() - puzzle_start_time
            stats['total'] += 1
            stats['total_time'] += elapsed

            valid, msg = validate_user_solution(user_input, current_puzzle)
            if valid:
                stats['solved'] += 1
                print(Colors.GREEN + f"\n✅ {msg}" + Colors.RESET)
                print(Colors.GREEN +
                      f"⏱  用时：{elapsed:.1f} 秒" + Colors.RESET)
                # 出新题
                current_puzzle = generate_puzzle(difficulty)
                puzzle_start_time = time.time()
            else:
                print(Colors.RED + f"\n❌ {msg}" + Colors.RESET)
                print(Colors.YELLOW + "请再试一次，或输入 /hint 查看提示" + Colors.RESET)
                # 不更换题目，不计入 stats（但计入了 total_time，修正一下）
                stats['total'] -= 1
                stats['total_time'] -= elapsed

    # 游戏结束，显示最终统计
    print("\n" + "=" * 50)
    print_stats(stats, final=True)
    print("\n" + Colors.CYAN + "感谢游玩！🎉" + Colors.RESET)


def print_stats(stats, final=False):
    """显示得分统计"""
    title = "最终统计" if final else "当前统计"
    print(Colors.BOLD + Colors.BLUE + f"\n📊 {title}：" + Colors.RESET)
    print(f"   总题数：{stats['total']}")
    if stats['total'] > 0:
        print(f"   答对：{stats['solved']} "
              f"({stats['solved'] / stats['total'] * 100:.1f}%)")
        print(f"   跳过：{stats['skipped']}")
        print(f"   提示使用：{stats['hints_used']} 次")
        avg_time = stats['total_time'] / stats['total']
        print(f"   平均用时：{avg_time:.1f} 秒/题")

    # 得分评级
    if stats['solved'] >= 10:
        rating = "🏆 大师级"
    elif stats['solved'] >= 5:
        rating = "⭐ 高手"
    elif stats['solved'] >= 1:
        rating = "👍 入门"
    else:
        rating = "🌱 继续加油"
    print(f"   评级：{rating}")


if __name__ == '__main__':
    try:
        play_game()
    except KeyboardInterrupt:
        print(Colors.YELLOW + "\n\n👋 游戏中断，再见！" + Colors.RESET)
    except EOFError:
        print(Colors.YELLOW + "\n\n👋 再见！" + Colors.RESET)
