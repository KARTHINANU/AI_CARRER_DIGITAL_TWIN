import re
import sys

def main():
    try:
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
                    const location = Array.isArray(item.loc) ? item.loc.filter(Boolean).join(" -> ") : "";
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

        # Insert helper_code after API_BASE_URL
        content = re.sub(r'(const API_BASE_URL = "[^"]+";)', r'\1\n' + helper_code, content)

        # 1. Update loadProfile (no change needed in fetch, just apiFetch)
        content = content.replace(
            'const res = await fetch(API_BASE_URL + "/auth/me"',
            'const res = await fetch(API_BASE_URL + "/auth/me"'
        ) # wait, I can just replace `await fetch(` with `await apiFetch(` overall?
        
    except Exception as e:
        print("Error:", e)
        sys.exit(1)

if __name__ == "__main__":
    main()
