import re
import glob

files = glob.glob('v2_ui/*.html')
for f in files:
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    content = re.sub(r'href="#"([^>]*>\s*<span[^>]*>[^<]*</span>\s*<span[^>]*>Knowledge Copilot</span>)', r'href="index.html"\1', content)
    content = re.sub(r'href="#"([^>]*>\s*<span[^>]*>[^<]*</span>\s*<span[^>]*>Knowledge Graph</span>)', r'href="graph.html"\1', content)
    content = re.sub(r'href="#"([^>]*>\s*<span[^>]*>[^<]*</span>\s*<span[^>]*>Maintenance Intelligence</span>)', r'href="maintenance.html"\1', content)

    with open(f, 'w', encoding='utf-8') as file:
        file.write(content)
