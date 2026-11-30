import re
with open("main.html", encoding="utf-8") as f:
    text = f.read()
# Extract all IDs containing 'tab' or 'nav' or 'section'
tabs = re.findall(r'id=[\'\"]([^\'\">]+)[\'\"]', text)
print("Sections/Tabs:", [t for t in tabs if 'tab' in t.lower() or 'nav' in t.lower() or 'panel' in t.lower()])
