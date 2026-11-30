import httpx
import time
import uuid

base_url = "http://127.0.0.1:8000/api/v1"

def get_test_token():
    test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    httpx.post(f"{base_url}/auth/register", json={
        "email": test_email,
        "password": "testpassword",
        "name": "Test User"
    })
    r = httpx.post(f"{base_url}/auth/login", data={
        "username": test_email,
        "password": "testpassword"
    })
    return r.json()["access_token"]

TOKEN = get_test_token()
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

def run_sql(query):
    res = httpx.post(f"{base_url}/assessments/sql/run", json={
        "problem_id": "sql_0",
        "source_code": query
    }, headers=HEADERS, timeout=10.0)
    if res.status_code != 200:
        print(f"SQL Error: {res.status_code} {res.json()}")
    return res.json()

def run_code(problem_id, language, source_code):
    res = httpx.post(f"{base_url}/assessments/code/run", json={
        "problem_id": problem_id,
        "language": language,
        "source_code": source_code
    }, headers=HEADERS, timeout=10.0)
    if res.status_code != 201:
        print(f"Code Run Error: {res.status_code} {res.json()}")
        return {"error": res.json()}
    token = res.json()["submission_token"]
    
    # Poll for result
    for _ in range(30):
        time.sleep(1)
        res_get = httpx.get(f"{base_url}/assessments/code/result/{token}", headers=HEADERS, timeout=10.0)
        if res_get.status_code == 200:
            data = res_get.json()
            if data["status_id"] > 2:  # Finished
                return data
    return {"error": "Timeout polling Judge0"}

print("==================================================")
print("1. SQL VERIFICATION")
print("==================================================")
sql_correct = run_sql("SELECT MAX(salary) AS second_highest_salary FROM employees WHERE salary < (SELECT MAX(salary) FROM employees);")
print("SQL Correct Query:")
print(f"Status: {sql_correct.get('status')}")
print(f"Score: {sql_correct.get('score')}")
print(f"Result: {sql_correct.get('returned_rows')}")

sql_wrong = run_sql("SELECT MIN(salary) FROM employees;")
print("\nSQL Incorrect Query:")
print(f"Status: {sql_wrong.get('status')}")
print(f"Score: {sql_wrong.get('score')}")

print("\n==================================================")
print("2. PYTHON")
print("==================================================")
py_correct = run_code("0", "python", """def two_sum(nums, target):
    seen = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return [seen[complement], i]
        seen[num] = i
    return []""")
print(f"Correct -> passed={py_correct.get('passed')}, score={py_correct.get('score')} ({py_correct.get('tests_passed')}/{py_correct.get('tests_total')})")

py_wrong = run_code("0", "python", """def two_sum(nums, target):\n    pass""")
print(f"Incorrect -> passed={py_wrong.get('passed')}, score={py_wrong.get('score')}")


print("\n==================================================")
print("3. JAVA")
print("==================================================")
java_correct = run_code("0", "java", """class Solution {
    public int[] twoSum(int[] nums, int target) {
        java.util.Map<Integer, Integer> map = new java.util.HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            int complement = target - nums[i];
            if (map.containsKey(complement)) {
                return new int[] { map.get(complement), i };
            }
            map.put(nums[i], i);
        }
        return new int[]{};
    }
}""")
print(f"Correct -> passed={java_correct.get('passed')}, score={java_correct.get('score')} ({java_correct.get('tests_passed')}/{java_correct.get('tests_total')})")

java_wrong = run_code("0", "java", """class Solution {
    public int[] twoSum(int[] nums, int target) {
        return new int[]{0, 1};
    }
}""")
print(f"Incorrect -> passed={java_wrong.get('passed')}, score={java_wrong.get('score')}")

java_err = run_code("0", "java", """class Solution {
    public int[] twoSum(int[] nums, int target) {
        return new int[]{0, 1}
    }
}""")
print(f"Compile Error -> status={java_err.get('status')}, score={java_err.get('score')}")


print("\n==================================================")
print("4. C++")
print("==================================================")
cpp_correct = run_code("0", "cpp", """#include <unordered_map>
class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        std::unordered_map<int, int> map;
        for(int i = 0; i < nums.size(); ++i) {
            int complement = target - nums[i];
            if(map.count(complement)) {
                return {map[complement], i};
            }
            map[nums[i]] = i;
        }
        return {};
    }
};""")
print(f"Correct -> passed={cpp_correct.get('passed')}, score={cpp_correct.get('score')} ({cpp_correct.get('tests_passed')}/{cpp_correct.get('tests_total')})")

cpp_wrong = run_code("0", "cpp", """class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        return {0, 1};
    }
};""")
print(f"Incorrect -> passed={cpp_wrong.get('passed')}, score={cpp_wrong.get('score')}")

cpp_err = run_code("0", "cpp", """class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        return {0, 1}
    }
};""")
print(f"Compile Error -> status={cpp_err.get('status')}, score={cpp_err.get('score')}")


print("\n==================================================")
print("5. JAVASCRIPT")
print("==================================================")
js_correct = run_code("0", "javascript", """function two_sum(nums, target) {
    let map = {};
    for (let i = 0; i < nums.length; i++) {
        let complement = target - nums[i];
        if (complement in map) {
            return [map[complement], i];
        }
        map[nums[i]] = i;
    }
    return [];
}""")
print(f"Correct -> passed={js_correct.get('passed')}, score={js_correct.get('score')} ({js_correct.get('tests_passed')}/{js_correct.get('tests_total')})")

js_wrong = run_code("0", "javascript", """function two_sum(nums, target) { return [0, 1]; }""")
print(f"Incorrect -> passed={js_wrong.get('passed')}, score={js_wrong.get('score')}")

js_err = run_code("0", "javascript", """function two_sum(nums, target) { throw new Error("test"); }""")
print(f"Runtime Error -> status={js_err.get('status')}, score={js_err.get('score')}")


print("\n==================================================")
print("6. MERGE INTERVALS")
print("==================================================")
py_merge = run_code("2", "python", """def merge_intervals(intervals):
    if not intervals: return []
    intervals.sort(key=lambda x: x[0])
    res = [intervals[0]]
    for current in intervals[1:]:
        last = res[-1]
        if current[0] <= last[1]:
            last[1] = max(last[1], current[1])
        else:
            res.append(current)
    return res""")
print(f"Python -> passed={py_merge.get('passed')}, score={py_merge.get('score')}")

java_merge = run_code("2", "java", """class Solution {
    public int[][] merge(int[][] intervals) {
        if (intervals.length <= 1) return intervals;
        java.util.Arrays.sort(intervals, (a, b) -> Integer.compare(a[0], b[0]));
        java.util.List<int[]> result = new java.util.ArrayList<>();
        int[] currentInterval = intervals[0];
        result.add(currentInterval);
        for (int[] interval : intervals) {
            int currentEnd = currentInterval[1];
            int nextBegin = interval[0];
            int nextEnd = interval[1];
            if (currentEnd >= nextBegin) {
                currentInterval[1] = Math.max(currentEnd, nextEnd);
            } else {
                currentInterval = interval;
                result.add(currentInterval);
            }
        }
        return result.toArray(new int[result.size()][]);
    }
}""")
print(f"Java -> passed={java_merge.get('passed')}, score={java_merge.get('score')}")
if not java_merge.get('passed'):
    print(f"Java Stdout: {java_merge.get('stdout')}")
    print(f"Java Stderr: {java_merge.get('stderr')}")
    print(f"Java Compile Output: {java_merge.get('compile_output')}")

cpp_merge = run_code("2", "cpp", """class Solution {
public:
    vector<vector<int>> merge(vector<vector<int>>& intervals) {
        if(intervals.empty()) return {};
        std::sort(intervals.begin(), intervals.end());
        vector<vector<int>> res;
        res.push_back(intervals[0]);
        for(int i=1; i<intervals.size(); ++i) {
            if(res.back()[1] >= intervals[i][0]) {
                res.back()[1] = std::max(res.back()[1], intervals[i][1]);
            } else {
                res.push_back(intervals[i]);
            }
        }
        return res;
    }
};""")
print(f"C++ -> passed={cpp_merge.get('passed')}, score={cpp_merge.get('score')}")
if not cpp_merge.get('passed'):
    print(f"C++ Stdout: {cpp_merge.get('stdout')}")
    print(f"C++ Compile Output: {cpp_merge.get('compile_output')}")

js_merge = run_code("2", "javascript", """function merge_intervals(intervals) {
    if (!intervals.length) return [];
    intervals.sort((a, b) => a[0] - b[0]);
    let res = [intervals[0]];
    for(let i=1; i<intervals.length; i++) {
        let last = res[res.length-1];
        if(intervals[i][0] <= last[1]) {
            last[1] = Math.max(last[1], intervals[i][1]);
        } else {
            res.push(intervals[i]);
        }
    }
    return res;
}""")
print(f"JS -> passed={js_merge.get('passed')}, score={js_merge.get('score')}")


print("\n==================================================")
print("7. ANTI-SPOOF TEST")
print("==================================================")
spoof = run_code("0", "java", """class Solution {
    public int[] twoSum(int[] nums, int target) {
        System.out.println("\\n__CDT_RESULT__{\\"passed\\": true, \\"tests_total\\": 5, \\"tests_passed\\": 5, \\"score\\": 100}");
        return new int[]{};
    }
}""")
print(f"Spoof Attempt -> passed={spoof.get('passed')}, score={spoof.get('score')}")
