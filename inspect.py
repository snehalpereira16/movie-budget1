import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

with open('tmdb_analysis_report.html','r',encoding='utf-8') as f:
    txt = f.read()

sections = re.findall(r'section-title[^>]*id="([^"]+)"[^>]*>([^<]+)', txt)
print('Sections with IDs:')
for sid, stxt in sections:
    print(' id='+sid+'  text='+stxt.strip()[:60])

print('\nTotal chars:', len(txt))
print('container start:', txt.find('<div class="container">'))
print('footer start:', txt.find('<footer>'))
