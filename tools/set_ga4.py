#!/usr/bin/env python3
"""GA4の測定IDを、トップページ（dist/index.html）と下層ページ用の dist/tracking.js に入れる。
使い方: python3 tools/set_ga4.py G-XXXXXXXXXX   （外すときは "" を渡す）"""
import re,sys,pathlib
D=pathlib.Path(__file__).resolve().parent.parent/'dist'
i=sys.argv[1].strip() if len(sys.argv)>1 else None
if i is None or (i and not re.fullmatch(r'G-[A-Z0-9]{6,12}',i)): sys.exit('G- から始まる測定IDを渡してください')
p=D/'tracking.js'; s=p.read_text(encoding='utf-8'); s,n=re.subn(r'(ga4Id:\s*)"[^"]*"',lambda m:f'{m[1]}"{i}"',s); assert n==1; p.write_text(s,encoding='utf-8')
p=D/'index.html'; s=p.read_text(encoding='utf-8'); s=re.sub(r"gtag\('config','G-[A-Z0-9]+'\);\n",'',s)
a="gtag('config','AW-18146496318');\n"; assert s.count(a)==1
if i: s=s.replace(a,a+f"gtag('config','{i}');\n")
p.write_text(s,encoding='utf-8'); print('GA4:',i or 'なし')
