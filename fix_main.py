import re

def main():
    with open("main.html", "r", encoding="utf-8") as f:
        content = f.read()

    helper_code = """
function getReadableErrorMessage(errorData, fallback = "Something went wrong. Please try again.") {
    if (!errorData) return fallback;
    if (typeof errorData === "string") return errorData;
    if (Array.isArray(errorData)) {
        return errorData
            .map(item => getReadableErrorMessage(item, ""))
            .filter(Boolean)
            .join(", ") || fallback;
    }
    if (typeof errorData === "object") {
        if (Array.isArray(errorData.detail)) {
            return errorData.detail.map(item => {
                if (typeof item === "string") return item;
                if (item && typeof item === "object") {
                    const message = item.msg || item.message;
                    const location = Array.isArray(item.loc) ? item.loc.filter(Boolean).join(" \u2192 ") : "";
                    if (message && location) return `${location}: ${message}`;
                    return message || JSON.stringify(item);
                }
                return String(item);
            }).join(", ");
        }
        if (typeof errorData.detail === "string") return errorData.detail;
        if (typeof errorData.message === "string") return errorData.message;
        if (typeof errorData.error === "string") return errorData.error;
        if (errorData.error && typeof errorData.error === "object") return getReadableErrorMessage(errorData.error, fallback);
        try { return JSON.stringify(errorData); } catch { return fallback; }
    }
    return String(errorData);
}

async function apiFetch(url, options = {}) {
    let response;
    try {
        response = await fetch(url, options);
    } catch (e) {
        throw new Error("Network error. Please try again.");
    }
    let data;
    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
        try { data = await response.json(); } catch { data = null; }
    } else {
        try { data = await response.text(); } catch { data = null; }
    }
    if (!response.ok) {
        let fallback = `Request failed (${response.status})`;
        if (response.status === 401) fallback = "Session expired or invalid credentials.";
        if (response.status === 500) fallback = "Server error. Please try again later.";
        const message = getReadableErrorMessage(data, fallback);
        const err = new Error(message);
        err.status = response.status;
        err.data = data;
        throw err;
    }
    return data;
}
"""
    if "getReadableErrorMessage" not in content:
        content = re.sub(r'(const API_BASE_URL = "[^"]+";)', r'\1\n' + helper_code, content)

    # 1. DOMContentLoaded auth/me
    content = re.sub(
        r'const res = await fetch\(API_BASE_URL \+ "/auth/me", \{.*?\}\);\s*if \(res\.ok\) \{\s*const user = await res\.json\(\);\s*enterApp\(user\.name\);\s*\} else \{\s*localStorage\.removeItem\("access_token"\);\s*\}',
        r'const user = await apiFetch(API_BASE_URL + "/auth/me", { headers: { "Authorization": "Bearer " + token } });\n        enterApp(user.name);',
        content, flags=re.DOTALL
    )
    # Fix the catch block for DOMContentLoaded
    content = re.sub(
        r'\}\s*catch\(err\)\s*\{\s*console\.error\(err\);\s*\}',
        r'} catch(err) { localStorage.removeItem("access_token"); console.error(err); }',
        content, count=1, flags=re.DOTALL
    )

    # 2. handleSignup
    signup_old = r"""const res = await fetch\(API_BASE_URL \+ "/auth/register", \{
      method: "POST",
      headers: \{ "Content-Type": "application/json" \},
      body: JSON.stringify\(\{ name, email, password \}\)
    \}\);
    
    if \(!res\.ok\) \{
      const errData = await res\.json\(\);
      showAuthError\(errData\.detail \|\| 'Failed to register account\.'\);
      return false;
    \}"""
    signup_new = r"""await apiFetch(API_BASE_URL + "/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password })
    });"""
    content = re.sub(signup_old, signup_new, content)
    content = re.sub(
        r"showAuthError\('Network error\. Please try again\.'\);",
        r"showAuthError(err.message || 'Network error. Please try again.');",
        content, count=1
    )

    # 3. handleLogin
    login_old = r"""const res = await fetch\(API_BASE_URL \+ "/auth/login", \{
      method: "POST",
      headers: \{ "Content-Type": "application/x-www-form-urlencoded" \},
      body: params
    \}\);
    
    if \(!res\.ok\) \{
      showAuthError\('Invalid email or password\.'\);
      return false;
    \}
    
    const data = await res\.json\(\);
    localStorage\.setItem\("access_token", data\.access_token\);
    
    // Fetch user details
    const meRes = await fetch\(API_BASE_URL \+ "/auth/me", \{
      headers: \{ "Authorization": "Bearer " \+ data\.access_token \}
    \}\);
    
    if \(meRes\.ok\) \{
      const user = await meRes\.json\(\);
      enterApp\(user\.name\);
    \} else \{
      showAuthError\('Failed to fetch user profile\.'\);
    \}"""
    login_new = r"""const data = await apiFetch(API_BASE_URL + "/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: params
    });
    
    localStorage.setItem("access_token", data.access_token);
    
    // Fetch user details
    const user = await apiFetch(API_BASE_URL + "/auth/me", {
      headers: { "Authorization": "Bearer " + data.access_token }
    });
    
    enterApp(user.name);"""
    content = re.sub(login_old, login_new, content)
    content = re.sub(
        r"showAuthError\('Network error\. Please try again\.'\);",
        r"showAuthError(err.message || 'Network error. Please try again.');",
        content, count=1  # for login catch block
    )

    # 4. loadProfile
    load_profile_old = r"""const res = await fetch\(API_BASE_URL \+ "/profile", \{
      headers: \{ "Authorization": "Bearer " \+ token \}
    \}\);
    if \(res\.ok\) \{
      const data = await res\.json\(\);
      const userName = document\.getElementById\('side-name'\)\.textContent;
      twin\.profile = \{
        name: userName,
        degree: data\.degree,
        branch: data\.branch,
        cgpa: data\.cgpa,
        gradYear: data\.graduation_year,
        domain: data\.target_domain,
        role: data\.target_role
      \};
      document\.getElementById\('side-role'\)\.textContent = data\.target_role \|\| 'Not set';
    \} else if \(res\.status === 404\) \{
      twin\.profile = null;
    \}"""
    load_profile_new = r"""try {
      const data = await apiFetch(API_BASE_URL + "/profile", {
        headers: { "Authorization": "Bearer " + token }
      });
      const userName = document.getElementById('side-name').textContent;
      twin.profile = {
        name: userName,
        degree: data.degree,
        branch: data.branch,
        cgpa: data.cgpa,
        gradYear: data.graduation_year,
        domain: data.target_domain,
        role: data.target_role
      };
      document.getElementById('side-role').textContent = data.target_role || 'Not set';
    } catch (err) {
      if (err.status === 404) {
        twin.profile = null;
      } else {
        throw err;
      }
    }"""
    content = re.sub(load_profile_old, load_profile_new, content)

    # 5. loadResumes
    load_resumes_old = r"""const res = await fetch\(API_BASE_URL \+ "/resumes", \{
      headers: \{ "Authorization": "Bearer " \+ token \}
    \}\);
    if \(res\.ok\) \{
      const data = await res\.json\(\);
      if \(data && data\.length > 0\) \{
        data\.sort\(\(a,b\) => new Date\(b\.uploaded_at\) - new Date\(a\.uploaded_at\)\);
        populateResumeFromBackend\(data\[0\]\);
      \}
    \}"""
    load_resumes_new = r"""const data = await apiFetch(API_BASE_URL + "/resumes", {
      headers: { "Authorization": "Bearer " + token }
    });
    if (data && data.length > 0) {
      data.sort((a,b) => new Date(b.uploaded_at) - new Date(a.uploaded_at));
      populateResumeFromBackend(data[0]);
    }"""
    content = re.sub(load_resumes_old, load_resumes_new, content)

    # 6. saveProfile
    save_profile_old = r"""const res = await fetch\(API_BASE_URL \+ "/profile", \{
      method: "POST",
      headers: \{ "Content-Type": "application/json", "Authorization": "Bearer " \+ token \},
      body: JSON\.stringify\(payload\)
    \}\);
    
    if\(res\.ok\)\{
      await loadProfile\(\);
      goPage\('overview'\);
      refreshSidebarBadges\(\);
    \} else \{
      const err = await res\.json\(\);
      alert\("Failed to save profile: " \+ \(err\.detail \|\| "Unknown error"\)\);
    \}"""
    save_profile_new = r"""await apiFetch(API_BASE_URL + "/profile", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": "Bearer " + token },
      body: JSON.stringify(payload)
    });
    
    await loadProfile();
    goPage('overview');
    refreshSidebarBadges();"""
    content = re.sub(save_profile_old, save_profile_new, content)
    content = re.sub(r'alert\("Network error\. Could not save profile\."\);', r'alert(err.message || "Network error. Could not save profile.");', content)

    # 7. analyzeResume
    analyze_resume_old = r"""const res = await fetch\(API_BASE_URL \+ "/resumes/upload", \{
      method: "POST",
      headers: \{ "Authorization": "Bearer " \+ token \},
      body: formData
    \}\);
    
    if\(res\.ok\) \{
      const data = await res\.json\(\);
      populateResumeFromBackend\(data\);
      btn\.textContent = 'Upload another resume';
    \} else \{
      const err = await res\.json\(\);
      alert\("Failed to upload: " \+ \(err\.detail \|\| "Unknown error"\)\);
      btn\.textContent = 'Retry upload';
    \}"""
    analyze_resume_new = r"""const data = await apiFetch(API_BASE_URL + "/resumes/upload", {
      method: "POST",
      headers: { "Authorization": "Bearer " + token },
      body: formData
    });
    
    populateResumeFromBackend(data);
    btn.textContent = 'Upload another resume';"""
    content = re.sub(analyze_resume_old, analyze_resume_new, content)
    content = re.sub(r'alert\("Network error\."\);', r'alert(err.message || "Network error.");', content, count=1) # inside analyzeResume

    # 8. fetchSqlQuestions
    fetch_sql_old = r"""const res = await fetch\(API_BASE_URL \+ "/assessments/sql/questions", \{
      headers: \{ "Authorization": "Bearer " \+ token \}
    \}\);
    if \(res\.ok\) \{
      const data = await res\.json\(\);
      SQL_QUESTIONS = data\.map\(q => \(\{
        problem_id: q\.problem_id,
        title: q\.title,
        diff: "Medium", // Hardcoded diff since it wasn't returned
        desc: q\.description,
        schema: q\.schema_info
      \}\)\);
    \}"""
    fetch_sql_new = r"""const data = await apiFetch(API_BASE_URL + "/assessments/sql/questions", {
      headers: { "Authorization": "Bearer " + token }
    });
    SQL_QUESTIONS = data.map(q => ({
      problem_id: q.problem_id,
      title: q.title,
      diff: "Medium",
      desc: q.description,
      schema: q.schema_info
    }));"""
    content = re.sub(fetch_sql_old, fetch_sql_new, content)
    
    # 9. runQuestion (Coding)
    run_q_old = r"""const res = await fetch\(API_BASE_URL \+ "/assessments/code/run", \{
      method: "POST",
      headers: \{ "Content-Type": "application/json", "Authorization": "Bearer " \+ token \},
      body: JSON\.stringify\(\{ problem_id: String\(i\), language: codingLang, source_code: code \}\)
    \}\);
    
    if\(!res\.ok\)\{
      const err = await res\.json\(\);
      alert\("Execution error: " \+ \(err\.detail \|\| "Unknown error"\)\);
      btn\.disabled = false;
      btn\.textContent = 'Run tests \(Judge0\)';
      return;
    \}
    
    const data = await res\.json\(\);"""
    run_q_new = r"""const data = await apiFetch(API_BASE_URL + "/assessments/code/run", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": "Bearer " + token },
      body: JSON.stringify({ problem_id: String(i), language: codingLang, source_code: code })
    });"""
    content = re.sub(run_q_old, run_q_new, content)
    content = re.sub(r'alert\("Network error\."\);\s*btn\.disabled = false;\s*btn\.textContent = \'Run tests \(Judge0\)\';', 
                     r'alert(e.message || "Network error."); btn.disabled = false; btn.textContent = \'Run tests (Judge0)\';', content, count=1)
                     
    # 10. pollSubmission
    poll_sub_old = r"""const res = await fetch\(API_BASE_URL \+ "/assessments/code/result/" \+ submissionToken, \{
        headers: \{ "Authorization": "Bearer " \+ token \}
      \}\);
      if\(!res\.ok\) throw new Error\("Failed to fetch result"\);
      const data = await res\.json\(\);"""
    poll_sub_new = r"""const data = await apiFetch(API_BASE_URL + "/assessments/code/result/" + submissionToken, {
        headers: { "Authorization": "Bearer " + token }
      });"""
    content = re.sub(poll_sub_old, poll_sub_new, content)
    content = re.sub(r'alert\("Error checking result status\."\);', r'alert(e.message || "Error checking result status.");', content)

    # 11. runSqlQuestion
    run_sql_old = r"""const res = await fetch\(API_BASE_URL \+ "/assessments/sql/run", \{
      method: "POST",
      headers: \{ "Content-Type": "application/json", "Authorization": "Bearer " \+ token \},
      body: JSON\.stringify\(\{ problem_id: SQL_QUESTIONS\[i\]\.problem_id, source_code: code \}\)
    \}\);
    
    if\(!res\.ok\)\{
      const err = await res\.json\(\);
      alert\("Execution error: " \+ \(err\.detail \|\| "Unknown error"\)\);
      btn\.disabled = false;
      btn\.textContent = 'Run query';
      return;
    \}
    
    const data = await res\.json\(\);"""
    run_sql_new = r"""const data = await apiFetch(API_BASE_URL + "/assessments/sql/run", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": "Bearer " + token },
      body: JSON.stringify({ problem_id: SQL_QUESTIONS[i].problem_id, source_code: code })
    });"""
    content = re.sub(run_sql_old, run_sql_new, content)
    
    # Let's fix the catch parameter in runQuestion, pollSubmission, runSqlQuestion to ensure it uses the right variable name `err` or `e`
    # Replace catch(e) with catch(err) in the specific spots if they were e
    # Wait, using err.message handles it if we rename catch to err.
    content = re.sub(r'catch\(e\) \{', r'catch(err) {', content)
    content = re.sub(r'alert\(e\.message', r'alert(err.message', content)

    # Make sure we don't have object object anymore.
    # Write it back
    with open("main.html", "w", encoding="utf-8") as f:
        f.write(content)

if __name__ == "__main__":
    main()
