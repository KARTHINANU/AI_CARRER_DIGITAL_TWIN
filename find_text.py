import sys
with open("main.html", encoding="utf-8") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if "Career Readiness Index" in line:
        print(f"Match found at line {i+1}".encode('utf-8', 'replace').decode('utf-8'))
        start = max(0, i-5)
        end = min(len(lines), i+15)
        for j in range(start, end):
            try:
                print(f"{j+1}: {lines[j].strip()}".encode(sys.stdout.encoding, errors='replace').decode(sys.stdout.encoding))
            except Exception as e:
                pass
