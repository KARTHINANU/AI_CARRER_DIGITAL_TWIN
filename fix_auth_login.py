import os
import re

file_path = r"c:\Users\cheedella.karthikeya\OneDrive\Desktop\final_year_project\main.html"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Replace localStorage with sessionStorage everywhere related to access_token
content = content.replace('localStorage.getItem("access_token")', 'sessionStorage.getItem("access_token")')
content = content.replace('localStorage.setItem("access_token"', 'sessionStorage.setItem("access_token"')
content = content.replace('localStorage.removeItem("access_token")', 'sessionStorage.removeItem("access_token")')

# 2. Update apiFetch slightly to ensure we use the global sessionStorage token automatically if we want,
# but the prompt says: "Inspect whether main.html already has a fetch/API helper. If one exists, extend it rather than creating duplicate helpers."
# Currently apiFetch doesn't inject the token automatically. I'll modify apiFetch to inject it.

api_fetch_replacement = """async function apiFetch(url, options = {}) {
    const token = sessionStorage.getItem('access_token');
    const headers = new Headers(options.headers || {});
    
    if (token && !headers.has('Authorization')) {
        headers.set('Authorization', `Bearer ${token}`);
    }
    options.headers = headers;

    let response;
    try {
        response = await fetch(url, options);
    } catch (e) {
        throw new Error("Unable to connect to the server. Please make sure the backend is running.");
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
        if (response.status === 401) fallback = "Invalid email or password.";
        if (response.status >= 500) fallback = "Login failed. Please try again.";
        const message = getReadableErrorMessage(data, fallback);
        const err = new Error(message);
        err.status = response.status;
        err.data = data;
        throw err;
    }
    return data;
}"""

# Use regex to replace the old apiFetch
content = re.sub(r'async function apiFetch\(url,\s*options\s*=\s*\{\}\)\s*\{.*?\n\}', api_fetch_replacement, content, flags=re.DOTALL)


# 3. Update handleLogin
handle_login_replacement = """async function handleLogin(e){
  e.preventDefault();
  const email = document.getElementById('li-email').value.trim().toLowerCase();
  const password = document.getElementById('li-password').value;
  const btn = document.querySelector('#form-login button[type="submit"]');
  const originalText = btn.textContent;
  
  btn.disabled = true;
  btn.textContent = "Logging in...";
  
  try {
    const params = new URLSearchParams();
    params.append('username', email);
    params.append('password', password);
    
    const data = await apiFetch(API_BASE_URL + "/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: params
    });
    
    sessionStorage.setItem("access_token", data.access_token);
    
    // Fetch user details (apiFetch now injects token)
    const user = await apiFetch(API_BASE_URL + "/auth/me");
    
    enterApp(user.name);
  } catch (err) {
    let msg = err.message || 'Login failed. Please try again.';
    if(err.status === 401) msg = "Invalid email or password.";
    showAuthError(msg);
  } finally {
    btn.disabled = false;
    btn.textContent = originalText;
  }
  return false;
}"""

content = re.sub(r'async function handleLogin\(e\)\{.*?\n\}', handle_login_replacement, content, flags=re.DOTALL)


# 4. Update handleSignup
handle_signup_replacement = """async function handleSignup(e){
  e.preventDefault();
  const name = document.getElementById('su-name').value.trim();
  const email = document.getElementById('su-email').value.trim().toLowerCase();
  const password = document.getElementById('su-password').value;
  const btn = document.querySelector('#form-signup button[type="submit"]');
  const originalText = btn.textContent;
  
  btn.disabled = true;
  btn.textContent = "Signing up...";
  
  try {
    await apiFetch(API_BASE_URL + "/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password })
    });
    
    // On success, transition to login
    switchAuthTab('login');
    document.getElementById('li-email').value = email;
    showAuthError('Account created successfully! Please log in.');
    // Change error styling to success momentarily
    const el = document.getElementById('auth-error');
    el.style.backgroundColor = 'var(--cyan-dim)';
    el.style.borderColor = 'var(--cyan)';
    el.style.color = 'var(--cyan)';
    setTimeout(() => {
        el.style.backgroundColor = '';
        el.style.borderColor = '';
        el.style.color = '';
    }, 5000);

  } catch (err) {
    showAuthError(err.message || 'Network error. Please try again.');
  } finally {
    btn.disabled = false;
    btn.textContent = originalText;
  }
  return false;
}"""

content = re.sub(r'async function handleSignup\(e\)\{.*?\n\}', handle_signup_replacement, content, flags=re.DOTALL)


with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
print("Updated main.html")
