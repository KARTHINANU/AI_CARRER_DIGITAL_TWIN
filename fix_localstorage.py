def main():
    with open("main.html", "r", encoding="utf-8") as f:
        html = f.read()

    # Find the block and replace localStorage with sessionStorage and let apiFetch handle headers
    old_code = """    const token = localStorage.getItem("access_token");
    if(token && twin.profile && twin.profile.domain && twin.profile.role) {
      const gapRes = await apiFetch(API_BASE_URL + `/skill-gaps?target_domain=${encodeURIComponent(twin.profile.domain)}&target_role=${encodeURIComponent(twin.profile.role)}`, {
        headers: { "Authorization": "Bearer " + token }
      });"""

    new_code = """    const token = sessionStorage.getItem("access_token");
    if(token && twin.profile && twin.profile.domain && twin.profile.role) {
      const gapRes = await apiFetch(API_BASE_URL + `/skill-gaps?target_domain=${encodeURIComponent(twin.profile.domain)}&target_role=${encodeURIComponent(twin.profile.role)}`);"""
      
    if old_code in html:
        html = html.replace(old_code, new_code)
        with open("main.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("Patched main.html: Removed localStorage and manual headers")
    else:
        print("Could not find the exact code block to replace!")

if __name__ == "__main__":
    main()
