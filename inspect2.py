import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

with open('tmdb_analysis_report.html','r',encoding='utf-8') as f:
    txt = f.read()

# find section-titles that have NO id=
titles = re.findall(r'<div class="section-title">([\s\S]*?)</div>', txt)
print('Section titles (no id):')
for t in titles:
    print(' [' + t.strip()[:80] + ']')
