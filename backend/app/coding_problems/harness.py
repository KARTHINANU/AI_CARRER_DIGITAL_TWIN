import json
from app.coding_problems.problems import CodingProblem

def build_harness(language: str, source_code: str, problem: CodingProblem, secret_marker: str) -> str:
    if language == "python":
        return _build_python_harness(source_code, problem, secret_marker)
    elif language == "javascript":
        return _build_javascript_harness(source_code, problem, secret_marker)
    elif language == "java":
        return _build_java_harness(source_code, problem, secret_marker)
    elif language == "cpp":
        return _build_cpp_harness(source_code, problem, secret_marker)
    else:
        return source_code

def _build_python_harness(source_code: str, problem: CodingProblem, secret_marker: str) -> str:
    test_cases_json = json.dumps([{"input": tc["input"], "expected": tc["expected"]} for tc in problem.test_cases])
    return f"""
import json
import sys

# CANDIDATE CODE START
{source_code}
# CANDIDATE CODE END

def __run_cdt_tests():
    test_cases = json.loads('''{test_cases_json}''')
    passed = 0
    total = len(test_cases)
    
    for i, tc in enumerate(test_cases):
        try:
            args = tc['input']
            expected = tc['expected']
            if not isinstance(args, (list, tuple)): args = (args,)
            actual = {problem.function_name}(*args)
            if actual == expected:
                passed += 1
        except Exception:
            pass
            
    result = {{
        "passed": passed == total,
        "tests_passed": passed,
        "tests_total": total,
        "score": int((passed / total) * 100) if total > 0 else 0
    }}
    print(f"\\n__{secret_marker}__{{json.dumps(result)}}")

if __name__ == '__main__':
    __run_cdt_tests()
"""

def _build_javascript_harness(source_code: str, problem: CodingProblem, secret_marker: str) -> str:
    test_cases_json = json.dumps([{"input": tc["input"], "expected": tc["expected"]} for tc in problem.test_cases])
    return f"""
// CANDIDATE CODE START
{source_code}
// CANDIDATE CODE END

const test_cases = JSON.parse('{test_cases_json}');
let passed = 0;
for(let i=0; i<test_cases.length; i++){{
    try {{
        let args = test_cases[i].input;
        if(!Array.isArray(args)) args = [args];
        let actual = {problem.function_name}(...args);
        if(JSON.stringify(actual) === JSON.stringify(test_cases[i].expected)){{
            passed++;
        }}
    }} catch(e) {{}}
}}
const result = {{
    passed: passed === test_cases.length,
    tests_passed: passed,
    tests_total: test_cases.length,
    score: test_cases.length > 0 ? Math.floor((passed / test_cases.length) * 100) : 0
}};
console.log(`\\n__${{'{secret_marker}'}}__${{JSON.stringify(result)}}`);
"""

def _java_literal(val):
    if isinstance(val, str): return f'"{val}"'
    if isinstance(val, bool): return "true" if val else "false"
    if isinstance(val, int): return str(val)
    if isinstance(val, list):
        if len(val)>0 and isinstance(val[0], list):
            inner = ", ".join("{" + ", ".join(str(x) for x in sub) + "}" for sub in val)
            return f"new int[][]{{{inner}}}"
        else:
            inner = ", ".join(str(x) for x in val)
            return f"new int[]{{{inner}}}"
    return str(val)

def _cpp_literal(val):
    if isinstance(val, str): return f'"{val}"'
    if isinstance(val, bool): return "true" if val else "false"
    if isinstance(val, int): return str(val)
    if isinstance(val, list):
        if len(val)>0 and isinstance(val[0], list):
            inner = ", ".join(_cpp_literal(x) for x in val)
            return f"vector<vector<int>>{{{inner}}}"
        else:
            inner = ", ".join(_cpp_literal(x) for x in val)
            return f"vector<int>{{{inner}}}"
    return str(val)

def _build_java_harness(source_code: str, problem: CodingProblem, secret_marker: str) -> str:
    fn_map = {
        "two_sum": "twoSum",
        "longest_unique_substring": "lengthOfLongestSubstring",
        "merge_intervals": "merge"
    }
    jfn = fn_map.get(problem.function_name, problem.function_name)
    
    tests_code = []
    for tc in problem.test_cases:
        args = tc["input"]
        expected = tc["expected"]
        if not isinstance(args, (list, tuple)): args = (args,)
        arg_str = ", ".join(_java_literal(a) for a in args)
        exp_str = _java_literal(expected)
        
        tests_code.append(f"""
        try {{
            Object actual = sol.{jfn}({arg_str});
            Object expectedObj = {exp_str};
            if (actual instanceof int[]) {{
                if (Arrays.equals((int[])actual, (int[])expectedObj)) passed++;
            }} else if (actual instanceof int[][]) {{
                if (Arrays.deepEquals((int[][])actual, (int[][])expectedObj)) passed++;
            }} else if (actual.equals(expectedObj)) {{
                passed++;
            }}
        }} catch(Exception e) {{}}
        """)
        
    tests_str = "\n".join(tests_code)
    
    return f"""import java.util.*;
{source_code}

public class Main {{
    public static void main(String[] args) {{
        Solution sol = new Solution();
        int passed = 0;
        int total = {len(problem.test_cases)};
        {tests_str}
        
        int score = total > 0 ? (passed * 100 / total) : 0;
        boolean isPassed = passed == total;
        System.out.println("\\n__{secret_marker}__{{\\"passed\\":" + isPassed + ",\\"tests_passed\\":" + passed + ",\\"tests_total\\":" + total + ",\\"score\\":" + score + "}}");
    }}
}}
"""

def _build_cpp_harness(source_code: str, problem: CodingProblem, secret_marker: str) -> str:
    fn_map = {
        "two_sum": "twoSum",
        "longest_unique_substring": "lengthOfLongestSubstring",
        "merge_intervals": "merge"
    }
    cfn = fn_map.get(problem.function_name, problem.function_name)
    
    tests_code = []
    for tc in problem.test_cases:
        args = tc["input"]
        expected = tc["expected"]
        if not isinstance(args, (list, tuple)): args = (args,)
        
        args_decl = []
        args_vars = []
        for i, a in enumerate(args):
            args_decl.append(f"auto arg{i} = {_cpp_literal(a)};")
            args_vars.append(f"arg{i}")
            
        args_decl_str = "\n            ".join(args_decl)
        args_vars_str = ", ".join(args_vars)
        exp_str = _cpp_literal(expected)
        
        tests_code.append(f"""
        try {{
            {args_decl_str}
            auto actual = sol.{cfn}({args_vars_str});
            auto expectedObj = {exp_str};
            if (actual == expectedObj) passed++;
        }} catch(...) {{}}
        """)
        
    tests_str = "\n".join(tests_code)
    
    return f"""#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
using namespace std;

{source_code}

int main() {{
    Solution sol;
    int passed = 0;
    int total = {len(problem.test_cases)};
    
    {tests_str}
    
    int score = total > 0 ? (passed * 100 / total) : 0;
    string isPassed = (passed == total) ? "true" : "false";
    cout << "\\n__{secret_marker}__{{\\"passed\\":" << isPassed << ",\\"tests_passed\\":" << passed << ",\\"tests_total\\":" << total << ",\\"score\\":" << score << "}}" << endl;
    return 0;
}}
"""
