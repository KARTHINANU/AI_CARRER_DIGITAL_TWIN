from typing import Dict, Any, List

class CodingProblem:
    def __init__(self, problem_id: str, function_name: str, test_cases: List[Dict[str, Any]]):
        self.problem_id = problem_id
        self.function_name = function_name
        self.test_cases = test_cases  # List of {"input": args_tuple_or_val, "expected": expected_val}

PROBLEMS = {
    "0": CodingProblem(
        problem_id="0",
        function_name="two_sum",
        test_cases=[
            {"input": ([2, 7, 11, 15], 9), "expected": [0, 1]},
            {"input": ([3, 2, 4], 6), "expected": [1, 2]},
            {"input": ([3, 3], 6), "expected": [0, 1]},
            # Hidden cases
            {"input": ([0, 4, 3, 0], 0), "expected": [0, 3]},
            {"input": ([-1, -2, -3, -4, -5], -8), "expected": [2, 4]},
        ]
    ),
    "1": CodingProblem(
        problem_id="1",
        function_name="longest_unique_substring",
        test_cases=[
            {"input": ("abcabcbb",), "expected": 3},
            {"input": ("bbbbb",), "expected": 1},
            {"input": ("pwwkew",), "expected": 3},
            {"input": ("",), "expected": 0},
            # Hidden cases
            {"input": (" ",), "expected": 1},
            {"input": ("au",), "expected": 2},
            {"input": ("dvdf",), "expected": 3},
        ]
    ),
    "2": CodingProblem(
        problem_id="2",
        function_name="merge_intervals",
        test_cases=[
            {"input": ([[1,3],[2,6],[8,10],[15,18]],), "expected": [[1,6],[8,10],[15,18]]},
            {"input": ([[1,4],[4,5]],), "expected": [[1,5]]},
            # Hidden cases
            {"input": ([[1,4],[0,4]],), "expected": [[0,4]]},
            {"input": ([[1,4],[2,3]],), "expected": [[1,4]]},
            {"input": ([[1,10],[2,3],[4,5],[6,7],[8,9]],), "expected": [[1,10]]},
        ]
    )
}

def get_problem(problem_id: str) -> CodingProblem | None:
    return PROBLEMS.get(str(problem_id))
