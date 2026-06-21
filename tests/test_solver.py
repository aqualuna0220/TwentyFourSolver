"""
TwentyFourSolver 测试用例

测试内容：
  1. 核心求解器正确性（有解 / 无解）
  2. 表达式求值器
  3. 用户解答验证
  4. 边界情况
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import unittest
from fractions import Fraction
from solver import (
    solve_24, has_solution, get_one_solution,
    evaluate_expression, validate_user_solution, generate_puzzle
)


class TestSolver(unittest.TestCase):
    """核心求解器测试"""

    def test_known_solvable(self):
        """已知有解的组合"""
        test_cases = [
            [1, 2, 3, 4],
            [8, 3, 8, 3],   # 8/(3-8/3)=24
            [6, 6, 6, 6],   # 6+6+6+6=24
            [3, 3, 8, 8],   # 8/(3-8/3)=24 变体
            [1, 5, 5, 5],   # (5-1/5)*5=24
        ]
        for nums in test_cases:
            with self.subTest(nums=nums):
                solutions = solve_24(nums)
                self.assertGreater(len(solutions), 0,
                                   f"{nums} 应该有解")

    def test_known_unsolvable(self):
        """已知无解的组合"""
        unsolvable = [
            [1, 1, 1, 1],
            [1, 1, 1, 2],
            [2, 2, 2, 2],  # 四个数全相同且无法组合成24
        ]
        for nums in unsolvable:
            with self.subTest(nums=nums):
                solutions = solve_24(nums)
                self.assertEqual(len(solutions), 0,
                                 f"{nums} 应该无解，但找到: {solutions[:3]}")

    def test_has_solution(self):
        """has_solution 快速判断函数"""
        self.assertTrue(has_solution([1, 2, 3, 4]))
        self.assertFalse(has_solution([1, 1, 1, 1]))

    def test_get_one_solution(self):
        """获取单个解"""
        sol = get_one_solution([1, 2, 3, 4])
        self.assertIsNotNone(sol)
        # 验证找到的解确实等于 24
        result = evaluate_expression(sol)
        self.assertEqual(result, Fraction(24))

        # 无解返回 None
        sol = get_one_solution([1, 1, 1, 1])
        self.assertIsNone(sol)

    def test_all_solutions_equal_24(self):
        """所有返回的解求值后都应等于 24"""
        nums = [1, 2, 3, 4]
        for sol in solve_24(nums):
            result = evaluate_expression(sol)
            self.assertEqual(result, Fraction(24),
                             f"表达式 {sol} 结果应为 24，实际为 {float(result):g}")

    def test_solution_uniqueness(self):
        """解的去重"""
        solutions = solve_24([1, 2, 3, 4])
        self.assertEqual(len(solutions), len(set(solutions)),
                         "解列表中不应有重复")

    def test_invalid_input(self):
        """非法输入"""
        with self.assertRaises(ValueError):
            solve_24([1, 2, 3])  # 只有3个数字

    def test_fraction_precision(self):
        """验证 Fraction 精确运算 — 浮点数会出错的情况"""
        # 8/(3-8/3)=24，浮点数计算可能得到 23.999...
        solutions = solve_24([8, 3, 8, 3])
        self.assertGreater(len(solutions), 0)
        sol = solutions[0]
        self.assertEqual(evaluate_expression(sol), Fraction(24))


class TestEvaluator(unittest.TestCase):
    """表达式求值器测试"""

    def test_basic_arithmetic(self):
        """基本四则运算"""
        self.assertEqual(evaluate_expression("1+2"), Fraction(3))
        self.assertEqual(evaluate_expression("10-3"), Fraction(7))
        self.assertEqual(evaluate_expression("3*8"), Fraction(24))
        self.assertEqual(evaluate_expression("48/2"), Fraction(24))

    def test_parentheses(self):
        """括号优先级"""
        self.assertEqual(evaluate_expression("(1+2)*3"), Fraction(9))
        self.assertEqual(evaluate_expression("1+(2*3)"), Fraction(7))
        self.assertEqual(evaluate_expression("(8-3)*(3+1)"), Fraction(20))

    def test_precedence(self):
        """运算符优先级：* / 高于 + -"""
        self.assertEqual(evaluate_expression("1+2*3"), Fraction(7))
        self.assertEqual(evaluate_expression("1*2+3"), Fraction(5))
        self.assertEqual(evaluate_expression("8-3*2"), Fraction(2))

    def test_complex_24_expressions(self):
        """24点典型表达式"""
        self.assertEqual(evaluate_expression("(1+2+3)*4"), Fraction(24))
        self.assertEqual(evaluate_expression("8/(3-8/3)"), Fraction(24))
        self.assertEqual(evaluate_expression("6+6+6+6"), Fraction(24))
        self.assertEqual(evaluate_expression("(5-1/5)*5"), Fraction(24))

    def test_division_by_zero(self):
        """除以零"""
        with self.assertRaises(ValueError):
            evaluate_expression("1/0")

    def test_empty_expression(self):
        """空表达式"""
        with self.assertRaises(ValueError):
            evaluate_expression("")

    def test_invalid_characters(self):
        """非法字符"""
        with self.assertRaises(ValueError):
            evaluate_expression("1+2&3")

    def test_unmatched_paren_left(self):
        with self.assertRaises(ValueError):
            evaluate_expression("(1+2")

    def test_unmatched_paren_right(self):
        with self.assertRaises(ValueError):
            evaluate_expression("1+2)")


class TestValidateUserSolution(unittest.TestCase):
    """用户解答验证测试"""

    def test_correct_solution(self):
        """正确解答"""
        valid, msg = validate_user_solution("(1+2+3)*4", [1, 2, 3, 4])
        self.assertTrue(valid, msg)
        self.assertIn("正确", msg)

    def test_wrong_result(self):
        """结果不为 24"""
        valid, msg = validate_user_solution("1+2+3+4", [1, 2, 3, 4])
        self.assertFalse(valid)
        self.assertIn("不等于 24", msg)

    def test_wrong_numbers(self):
        """使用了不在题目中的数字"""
        valid, msg = validate_user_solution("5*6-3-3", [5, 6, 3, 3])
        # 这个是正确使用
        self.assertTrue(valid)
        # 测试错误使用
        valid, msg = validate_user_solution("(1+2)*8", [1, 2, 3, 4])
        # (1+2)*8 使用了 8 但题目中没有 8
        self.assertFalse(valid)

    def test_reuse_number(self):
        """重复使用数字"""
        valid, msg = validate_user_solution("3*8", [3, 8, 1, 2])
        self.assertFalse(valid)


class TestGeneratePuzzle(unittest.TestCase):
    """题目生成器测试"""

    def test_generate_easy(self):
        puzzle = generate_puzzle('easy')
        self.assertEqual(len(puzzle), 4)
        self.assertTrue(all(1 <= n <= 13 for n in puzzle))
        self.assertTrue(has_solution(puzzle))
        self.assertGreaterEqual(len(solve_24(puzzle)), 3)

    def test_generate_medium(self):
        puzzle = generate_puzzle('medium')
        self.assertEqual(len(puzzle), 4)
        self.assertTrue(all(1 <= n <= 13 for n in puzzle))
        self.assertTrue(has_solution(puzzle))

    def test_generate_hard(self):
        puzzle = generate_puzzle('hard')
        self.assertEqual(len(puzzle), 4)
        self.assertTrue(all(1 <= n <= 13 for n in puzzle))
        # hard 不一定有解，只验证格式正确

    def test_generate_100_puzzles(self):
        """压力测试：生成100道题保证不卡死"""
        for _ in range(100):
            puzzle = generate_puzzle('medium')
            self.assertEqual(len(puzzle), 4)


if __name__ == '__main__':
    unittest.main()
