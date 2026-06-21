"""
TwentyFourSolver — 核心求解引擎

基于回溯法（Backtracking）穷举所有可能的运算组合，利用 Fraction
进行精确有理数运算以避免浮点精度问题（如经典的 8/(3-8/3)=24）。

核心算法：
  1. 从 n 个数中任选两个数 a, b
  2. 尝试六种运算：a+b, a-b, b-a, a*b, a/b, b/a（排除除零）
  3. 将结果 c 替换 a, b，得到 n-1 个数，递归求解
  4. 当只剩 1 个数时，判断是否等于 24
  5. 回溯，尝试所有组合

时间复杂度：O(C(n,2) * 6 * ...) — 对于 4 个数字足够快
空间复杂度：O(n) 递归深度
"""

from fractions import Fraction
from typing import List, Tuple, Optional

# 运算符号映射
OPS = {
    '+': lambda a, b: a + b,
    '-': lambda a, b: a - b,
    '*': lambda a, b: a * b,
    '/': lambda a, b: a / b,
}


def solve_24(nums: List[int]) -> List[str]:
    """
    求解 24 点，返回所有不同解的表达式列表。

    Args:
        nums: 4 个整数的列表 (通常 1-13，代表扑克牌 A-K)

    Returns:
        所有解的表达式字符串列表，无解时返回空列表

    Examples:
        >>> solve_24([1, 2, 3, 4])
        ['((1 + 2) + 3) * 4', '(1 + (2 + 3)) * 4', ...]
        >>> solve_24([1, 1, 1, 1])
        []
    """
    if len(nums) != 4:
        raise ValueError("24点游戏需要恰好4个数字")

    # 每个数字初始化为 (值, 表达式字符串)
    items = [(Fraction(n), str(n)) for n in nums]
    solutions = set()  # 使用 set 去重
    _solve(items, solutions)
    return sorted(solutions)


def has_solution(nums: List[int]) -> bool:
    """
    判断给定数字是否有解。

    Args:
        nums: 4 个整数的列表

    Returns:
        True 表示至少存在一个解
    """
    items = [(Fraction(n), str(n)) for n in nums]
    solutions = set()
    _solve(items, solutions)
    return len(solutions) > 0


def get_one_solution(nums: List[int]) -> Optional[str]:
    """
    获取一个解（用于提示功能）。

    Args:
        nums: 4 个整数的列表

    Returns:
        一个表达式字符串，无解返回 None
    """
    solutions = solve_24(nums)
    return solutions[0] if solutions else None


def _solve(items: List[Tuple[Fraction, str]], solutions: set) -> None:
    """
    回溯法核心递归求解。

    Args:
        items: (值, 表达式) 的列表
        solutions: 收集解的集合（原地修改）
    """
    n = len(items)

    if n == 1:
        value, expr = items[0]
        # 判断是否等于 24（使用 Fraction 精确比较）
        if value == Fraction(24):
            solutions.add(expr)
        return

    # 任选两个不同的数
    for i in range(n):
        for j in range(n):
            if i == j:
                continue

            a_val, a_expr = items[i]
            b_val, b_expr = items[j]

            # 构建剩余列表（过滤掉位置 i 和 j 的元素）
            remaining = []
            for k in range(n):
                if k != i and k != j:
                    remaining.append(items[k])

            # 尝试六种运算（+ - * /，以及减法和除法的反向）
            # 1. 加法 a + b
            _try_op(a_val, b_val, a_expr, b_expr, '+', remaining, solutions)

            # 2. 减法 a - b
            _try_op(a_val, b_val, a_expr, b_expr, '-', remaining, solutions)

            # 3. 减法 b - a
            _try_op(b_val, a_val, b_expr, a_expr, '-', remaining, solutions)

            # 4. 乘法 a * b
            _try_op(a_val, b_val, a_expr, b_expr, '*', remaining, solutions)

            # 5. 除法 a / b
            if b_val != 0:
                _try_op(a_val, b_val, a_expr, b_expr, '/', remaining, solutions)

            # 6. 除法 b / a
            if a_val != 0:
                _try_op(b_val, a_val, b_expr, a_expr, '/', remaining, solutions)


def _try_op(
    a_val: Fraction, b_val: Fraction,
    a_expr: str, b_expr: str,
    op: str,
    remaining: List[Tuple[Fraction, str]],
    solutions: set
) -> None:
    """
    尝试一种运算，计算新值并递归。
    """
    try:
        new_val = OPS[op](a_val, b_val)
    except ZeroDivisionError:
        return

    # 格式化表达式：根据运算符决定是否加括号
    # 减法和除法需要处理括号，确保表达式的语义正确
    new_expr = _format_expr(a_expr, b_expr, op)

    # 递归求解
    remaining.append((new_val, new_expr))
    _solve(remaining, solutions)
    remaining.pop()  # 回溯


def _format_expr(a_expr: str, b_expr: str, op: str) -> str:
    """
    格式化表达式，正确处理括号。

    对于加减法和乘除法，需要考虑操作数内部的运算符优先级：
    - 如果 a 内部包含 + 或 -，且当前运算是 * 或 /，需要给 a 加括号
    - 如果 b 内部包含 + 或 -，且当前运算需要，需要给 b 加括号
    """
    # 判断是否需要给操作数加括号
    def needs_paren(expr: str, is_rhs: bool = False) -> bool:
        """判断表达式在参与运算时是否需要括号"""
        # 纯数字不需要括号
        if expr.isdigit() or (expr.startswith('-') and expr[1:].isdigit()):
            return False
        # 已经被括号包裹的不需要再加
        if expr.startswith('(') and expr.endswith(')'):
            # 检查是否是一个完整的被括号包裹的表达式
            depth = 0
            for i, ch in enumerate(expr):
                if ch == '(':
                    depth += 1
                elif ch == ')':
                    depth -= 1
                if depth == 0 and i < len(expr) - 1:
                    return True  # 括号不完整包裹
                if depth == 0 and i == len(expr) - 1:
                    return False  # 完整被括号包裹
            return True
        return True  # 复合表达式需要括号

    a_need = needs_paren(a_expr)
    b_need = needs_paren(b_expr, is_rhs=True)

    a_str = f"({a_expr})" if a_need else a_expr
    b_str = f"({b_expr})" if b_need else b_expr

    return f"{a_str} {op} {b_str}"


# ========== 表达式求值器（基于栈，用于验证用户输入） ==========

def evaluate_expression(expr: str) -> Fraction:
    """
    基于栈求值中缀表达式，仅支持 +、-、*、/ 和括号。
    使用 Fraction 精确运算。

    算法：
      1. 词法分析：将字符串拆分为 token 列表
      2. 中缀转后缀（调度场算法 Shunting-yard Algorithm）
      3. 后缀表达式求值

    Args:
        expr: 中缀表达式字符串，如 "(1+2)*3"

    Returns:
        表达式的计算结果（Fraction 类型）

    Raises:
        ValueError: 表达式包含非法字符或格式错误
    """
    expr = expr.replace(' ', '')
    if not expr:
        raise ValueError("表达式不能为空")

    tokens = _tokenize(expr)
    postfix = _infix_to_postfix(tokens)
    result = _evaluate_postfix(postfix)
    return result


def _tokenize(expr: str) -> List[str]:
    """词法分析：将字符串拆分为 token 列表"""
    tokens = []
    i = 0
    while i < len(expr):
        ch = expr[i]
        if ch.isdigit():
            # 读取完整数字
            j = i
            while j < len(expr) and expr[j].isdigit():
                j += 1
            tokens.append(expr[i:j])
            i = j
        elif ch in '+-*/()':
            # 处理负号（表达式的开头或紧跟左括号后的 - 是一元负号）
            if ch == '-' and (i == 0 or expr[i - 1] == '('):
                # 一元负号：与后续数字合并
                j = i + 1
                while j < len(expr) and expr[j].isdigit():
                    j += 1
                if j > i + 1:
                    tokens.append(expr[i:j])  # 如 "-3"
                    i = j
                else:
                    raise ValueError(f"意外的负号在位置 {i}: {expr}")
            else:
                tokens.append(ch)
                i += 1
        else:
            raise ValueError(f"非法字符 '{ch}' 在表达式中")
    return tokens


def _infix_to_postfix(tokens: List[str]) -> List[str]:
    """
    调度场算法：中缀表达式转后缀表达式。

    使用栈处理运算符优先级：
      - *, / 优先级高于 +, -
      - 左括号压栈，遇到右括号时弹栈
    """
    precedence = {'+': 1, '-': 1, '*': 2, '/': 2}
    output = []
    stack = []  # 运算符栈

    for token in tokens:
        if token.lstrip('-').isdigit():
            # 操作数直接输出
            output.append(token)
        elif token in '+-*/':
            # 弹出优先级不低于当前运算符的栈顶元素
            while (stack and stack[-1] != '(' and
                   precedence.get(stack[-1], 0) >= precedence[token]):
                output.append(stack.pop())
            stack.append(token)
        elif token == '(':
            stack.append(token)
        elif token == ')':
            # 弹出直到遇到左括号
            while stack and stack[-1] != '(':
                output.append(stack.pop())
            if not stack:
                raise ValueError("括号不匹配：缺少 '('")
            stack.pop()  # 丢弃左括号
        else:
            raise ValueError(f"非法 token: {token}")

    # 弹出剩余运算符
    while stack:
        op = stack.pop()
        if op == '(':
            raise ValueError("括号不匹配：缺少 ')'")
        output.append(op)

    return output


def _evaluate_postfix(postfix: List[str]) -> Fraction:
    """后缀表达式求值（基于栈）"""
    stack = []

    for token in postfix:
        if token.lstrip('-').isdigit():
            stack.append(Fraction(int(token)))
        elif token in '+-*/':
            if len(stack) < 2:
                raise ValueError(f"表达式格式错误：运算符 '{token}' 缺少操作数")
            b = stack.pop()
            a = stack.pop()
            try:
                result = OPS[token](a, b)
                stack.append(result)
            except ZeroDivisionError:
                raise ValueError("除数不能为零")
        else:
            raise ValueError(f"非法 token: {token}")

    if len(stack) != 1:
        raise ValueError("表达式格式错误：多余的数")

    return stack[0]


def validate_user_solution(user_expr: str, nums: List[int]) -> Tuple[bool, str]:
    """
    验证用户的解答是否正确。

    Args:
        user_expr: 用户输入的表达式，如 "((1+2)+3)*4"
        nums: 题目给定的 4 个数字

    Returns:
        (is_valid, message): 是否通过验证及说明信息
    """
    # 1. 检查是否只使用了给定数字（且每个数字只用一次）
    try:
        used_digits = [int(t) for t in _tokenize(user_expr.replace(' ', ''))
                       if t.lstrip('-').isdigit()]
    except ValueError as e:
        return False, f"表达式格式错误：{e}"

    expected = sorted(nums)
    actual = sorted(used_digits)
    if actual != expected:
        return False, f"使用的数字 {used_digits} 与题目 {nums} 不匹配（每个数字必须恰好用一次）"

    # 2. 求值
    try:
        result = evaluate_expression(user_expr)
    except (ValueError, ZeroDivisionError) as e:
        return False, f"表达式计算错误：{e}"

    # 3. 检查结果是否为 24
    if result == Fraction(24):
        return True, f"正确！{user_expr} = 24"
    else:
        return False, f"结果为 {float(result):g}，不等于 24"


# ========== 题目生成器 ==========

def generate_puzzle(difficulty: str = 'medium') -> List[int]:
    """
    随机生成一道24点题目。

    Args:
        difficulty: 'easy' | 'medium' | 'hard'
          - easy: 保证有解且解较多
          - medium: 保证有解（默认）
          - hard: 不一定有解

    Returns:
        4 个整数的列表 (1-13)
    """
    import random

    max_attempts = 10000  # 安全上限，防止极端情况
    for _ in range(max_attempts):
        nums = [random.randint(1, 13) for _ in range(4)]

        if difficulty == 'hard':
            return nums  # 不一定有解，直接返回

        if has_solution(nums):
            if difficulty == 'easy':
                if len(solve_24(nums)) >= 3:
                    return nums
            else:
                return nums

    # 兜底：如果尝试了上限仍然找不到，返回一个已知有解的默认题目
    return [1, 2, 3, 4]


# ========== 命令行测试入口 ==========

if __name__ == '__main__':
    # 测试用例
    test_cases = [
        ([1, 2, 3, 4], True),    # 经典有解
        ([8, 3, 8, 3], True),    # 经典 8/(3-8/3)=24
        ([1, 1, 1, 1], False),   # 无解
        ([6, 6, 6, 6], True),    # 6+6+6+6=24
        ([3, 3, 8, 8], True),    # 8/(3-8/3)=24 变体
        ([1, 5, 5, 5], True),    # (5-1/5)*5=24
    ]

    print("=" * 60)
    print("TwentyFourSolver — 核心求解器测试")
    print("=" * 60)

    for nums, expected_has_sol in test_cases:
        solutions = solve_24(nums)
        has_sol = len(solutions) > 0
        status = "✓" if has_sol == expected_has_sol else "✗"
        print(f"\n{status} {nums}: {'有解' if has_sol else '无解'} "
              f"({'期望' + ('有解' if expected_has_sol else '无解')})")
        if solutions:
            for sol in solutions[:3]:  # 最多显示3个解
                print(f"    {sol}")
            if len(solutions) > 3:
                print(f"    ... 共 {len(solutions)} 个解")

    # 测试表达式求值器
    print("\n" + "-" * 60)
    print("表达式求值器测试")
    test_exprs = [
        ("(1+2+3)*4", 24),
        ("8/(3-8/3)", 24),
        ("6+6+6+6", 24),
        ("(5-1/5)*5", 24),
        ("3*8", 24),
    ]
    for expr, expected in test_exprs:
        try:
            result = evaluate_expression(expr)
            s = "✓" if result == Fraction(expected) else "✗"
            print(f"{s} {expr} = {float(result):g} (期望 {expected})")
        except ValueError as e:
            print(f"✗ {expr}: 错误 — {e}")

    # 测试题目生成
    print("\n" + "-" * 60)
    print("题目生成测试")
    for diff in ['easy', 'medium', 'hard']:
        puzzle = generate_puzzle(diff)
        sols = solve_24(puzzle)
        print(f"{diff:>6}: {puzzle} → {'有解' if sols else '无解'}"
              + (f" ({len(sols)} 个)" if sols else ""))

    print("\n" + "=" * 60)
    print("测试完成")
