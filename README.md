# 🃏 TwentyFourSolver — 24点求解器与挑战平台

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-25%2F25%20passed-brightgreen.svg)](tests/)

> 数算B课程大作业 · 基于回溯法的24点游戏求解引擎，涵盖递归、表达式树、栈求值等核心算法。

---

## 📖 项目背景

**24点游戏**是一款经典的数学益智游戏：给定 4 个数字（通常为 1~13 对应扑克牌 A~K），使用 `+ - × ÷` 四则运算和括号，组合成一个结果等于 24 的表达式，且每个数字必须恰好使用一次。

例如经典难题 `[8, 3, 8, 3]`：  
**答案：`8 ÷ (3 - 8 ÷ 3) = 24`**

本项目实现了：
- 🔍 **核心求解器**：基于回溯法穷举所有可能解，使用 `fractions.Fraction` 确保精确运算
- 🎮 **交互式 CLI 挑战模式**：随机出题，计时作答，难度分级
- 🖥️ **Tkinter 图形界面**：扑克牌风格可视化，一键提交/提示/查看全部解

**选题初衷：** 将课堂所学的回溯法、递归、栈、表达式树等数据结构与算法知识，落地为一个完整、可玩、可展示的项目。

---

## 🧠 核心算法

### 1. 回溯法求解引擎（`solver.py`）

**算法原理：**

```
solve(nums):
  若 len(nums) == 1:
    判断 nums[0] 是否等于 24 → 收集解
  否则：
    从 nums 中任选两个数 a, b
    对 (a, b) 尝试 6 种运算：
      a+b, a-b, b-a, a*b, a/b, b/a  (除零跳过)
    将结果 c 替换 a, b，得到新列表
    递归求解新列表  (回溯)
```

**时间复杂度分析：**
- 4 个数中选 2 个：C(4,2) = 6 种选择
- 每种选择尝试 6 种运算
- 每轮递归后剩 3 个数 → 2 个数 → 1 个数  
- 总探索空间：6×6 × 6×3 × 6×1 ≈ 3,888 条路径
- 实际运行 < 10ms，对于 24 点场景完全足够

**为什么用 `Fraction` 而非 `float`？**

经典难题 `8/(3-8/3)` 中，`3-8/3 = 1/3`，如果用浮点数得到 `0.333...`，最终 `8/0.333... ≈ 23.999...` ≠ 24 会导致漏解。`Fraction` 保持精确分数运算，不会出现浮点精度问题。

### 2. 表达式树与格式化

回溯过程中同时构造表达式字符串，正确处理括号优先级：

| 树结构 | 表达式形式 | 示例 |
|--------|-----------|------|
| 左倾 | `((a op b) op c) op d` | `((6*6)-6)-6` |
| 平衡 | `(a op b) op (c op d)` | `(1+2)*(3+5)` |
| 右倾 | `a op (b op (c op d))` | `8/(3-(8/3))` |

### 3. 表达式求值器（栈实现）

用户输入验证使用经典的**调度场算法（Shunting-yard Algorithm）**：
1. **词法分析**：将字符串拆分为 token 流
2. **中缀转后缀**：利用运算符栈处理优先级
3. **后缀求值**：利用操作数栈计算结果

整个过程也使用 `Fraction` 确保精度。

### 4. 课程知识点映射

| 知识点 | 应用位置 | 说明 |
|--------|----------|------|
| **回溯法 (Backtracking)** | `solver.py:_solve()` | 核心算法，穷举所有运算符组合后回溯 |
| **递归 (Recursion)** | `solver.py:_solve()` | n 个数 → n-1 个数的递归降维 |
| **表达式树 (Expression Tree)** | `solver.py:_format_expr()` | 5 种二叉树结构对应不同括号方式 |
| **栈 (Stack)** | `solver.py:_evaluate_postfix()` / `_infix_to_postfix()` | 后缀表达式求值与中缀转换 |
| **排列 (Permutation)** | `solver.py:_solve()` 中的双重循环 | 任选两个数的组合遍历 |
| **调度场算法 (Shunting-yard)** | `solver.py:_infix_to_postfix()` | 中缀转后缀处理运算符优先级 |

---

## 🚀 运行指南

### 环境要求

- Python 3.8+
- **无需安装任何第三方依赖**（仅使用标准库 `fractions`, `tkinter`, `unittest`）

### 安装与运行

```bash
# 克隆仓库
git clone https://github.com/aqualuna0220/TwentyFourSolver.git
cd TwentyFourSolver

# 运行核心求解器（展示求解能力）
python3 src/solver.py

# 运行 CLI 游戏模式
python3 src/game.py

# 运行 GUI 图形界面
python3 src/gui.py

# 运行测试
python3 -m unittest discover tests/ -v
```

### CLI 游戏操作说明

```
🎯 题目： [8] [3] [8] [3]   (数字: 8, 3, 8, 3)
输入表达式（如 (1+2+3)*4），输入 / 开头的命令获取更多功能：
>>> 8/(3-8/3)

✅ 正确！8/(3-8/3) = 24
⏱  用时：12.3 秒

命令列表：
  /help    — 显示帮助
  /hint    — 查看提示（一个解）
  /solve   — 显示所有解
  /skip    — 跳过当前题目
  /stats   — 显示得分统计
  /quit    — 退出游戏
```

---

## 📂 项目结构

```
TwentyFourSolver/
├── src/
│   ├── solver.py        # 核心求解引擎（回溯法 + 表达式求值）
│   ├── game.py          # CLI 交互式挑战模式
│   └── gui.py           # Tkinter 图形界面
├── tests/
│   └── test_solver.py   # 单元测试（25 个测试用例）
├── docs/
│   └── report.md        # 项目报告源文件（可导出 PDF）
├── README.md            # 项目主文档
├── LICENSE              # MIT 开源协议
└── requirements.txt     # 环境依赖（本项目仅使用标准库）
```

---

## 🧪 测试结果

```
$ python3 -m unittest discover tests/ -v

test_basic_arithmetic ............ ok
test_complex_24_expressions ..... ok
test_known_solvable ............. ok  (5 cases)
test_known_unsolvable ........... ok  (3 cases)
test_fraction_precision ......... ok
test_generate_100_puzzles ....... ok
...
Ran 25 tests in 4.253s
OK ✓
```

覆盖范围：核心求解正确性、表达式求值准确度、用户输入验证、边界情况处理、题目生成稳定性。

---

## 🤖 AI 工具声明

本项目在开发过程中使用了 **Claude Code (DeepSeek-V4-Pro)** 辅助开发，具体分工如下：

| 部分 | AI 辅助程度 | 说明 |
|------|:---:|------|
| **核心回溯算法** (`solver.py:_solve()`) | 辅助 | 算法思路和回溯框架由本人主导设计，AI 辅助优化了 `Fraction` 精度方案和表达式格式化逻辑 |
| **表达式求值器** (`solver.py:evaluate_expression()`) | 辅助 | 调度场算法为经典算法，AI 辅助实现了中缀转后缀的 token 化处理 |
| **CLI 游戏模式** (`game.py`) | 辅助 | 游戏流程和交互逻辑由本人设计，AI 辅助了终端颜色美化代码 |
| **GUI 界面** (`gui.py`) | 辅助 | Tkinter 布局和样式代码由 AI 生成框架，交互逻辑由本人调整完善 |
| **测试用例** (`test_solver.py`) | 辅助 | AI 辅助生成了测试框架和边界用例 |
| **README 文档** | 辅助 | AI 辅助格式化排版和部分文字润色 |

**所有 AI 生成代码均经过本人逐行审查和验证**，核心算法的正确性和边界条件由人工确认。

---

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源。

---

<p align="center">
  <sub>Made with ❤️ for 数算B · 2026 Spring</sub>
</p>
