import re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
s = open('ref.html', encoding='utf-8', errors='ignore').read()

BS = chr(92)
def grab(name):
    m = re.search(r'const\s+' + name + r'\s*=\s*([\[{])', s)
    if not m: return None
    i = m.start(1); d = 0; q = None
    for j in range(i, len(s)):
        c = s[j]
        if q:
            if c == q and s[j-1] != BS:
                q = None
        elif c in '"' + chr(39) + '`':
            q = c
        elif c in '[{':
            d += 1
        elif c in ']}':
            d -= 1
            if d == 0:
                return s[i:j+1]
    return None

for n in ['ROOMS','ROOM','NPCS','SKILLS','TRAITS','CHOICES','EVENTS','QUEST','TASKS']:
    v = grab(n)
    if v:
        print("=== %s (%d chars) ===" % (n, len(v)))
        print(v[:1200]); print()
