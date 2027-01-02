#!/usr/bin/env python3
"""記事ビルダー。content/<slug>.html（先頭にJSONの設定、<!--body-->のあとに本文）から dist/<slug>/index.html を作り、
記事一覧（dist/articles/index.html の目次部分）とサイトマップを content/catalog.json から更新する。
使い方: python3 tools/build.py          全記事を作り直す
"""
import json,re,html,pathlib,datetime
R=pathlib.Path(__file__).resolve().parent.parent; D=R/'dist'; C=R/'content'
BASE='https://consultenshoku.mikeikendojo.com'; SITE='CONSULT CAREER NOTE'; CSSV='0101d'
A8={'myvision':('4B3G6L+2CJLGA+5B0Y+63OYA','www10'),'axis':('4BC8N2+7NNV9M+4G96+60H7M','www19'),'assign':('4BC8N2+7Q1LOQ+49JS+C33KY','www12')}
def link(k,label,cls='btn',small=''):
    s=f'<small>{small}</small>' if small else ''
    c=f' class="{cls}"' if cls else ''
    return f'<a{c} data-affiliate="{k}" href="https://px.a8.net/svt/ejp?a8mat={A8[k][0]}" target="_blank" rel="nofollow sponsored noopener">{label}（PR）{s}</a>'
def cats(): return json.loads((C/'catalog.json').read_text(encoding='utf-8'))
def nav(): return '<nav class="gn" aria-label="テーマ"><div>'+''.join(f'<a href="/articles/#{c["id"]}">{c["nav"]}</a>' for c in cats())+'</div></nav>'
def top(): return f'<div class="top"><div class="w"><b><a href="/" style="color:inherit;text-decoration:none">{SITE}</a></b>事業会社からコンサルへ</div></div>'+nav()
FIRM='<dl><div><dt>料金</dt><dd>無料<small>採用した企業が費用を払う仕組み</small></dd></div><div><dt>未経験者</dt><dd>支援した人の約8割<small>MyVision公式サイトより</small></dd></div><div><dt>対策</dt><dd>模擬面接、書類の指導<small>ファーム別の選考対策もあり</small></dd></div><div><dt>口コミ</dt><dd>★4.8（860件）<small>Googleマップ、2026年12月28日時点</small></dd></div></dl>'
def add_toc(s):
    """本文の見出しから目次を作り、冒頭（class="fv"）のすぐ下に置く。何度実行しても1つだけ。"""
    s=re.sub(r'<details class="toc">.*?</details>\n?','',s,flags=re.S); n=0; items=[]
    def sub(x):
        nonlocal n
        tag,rest=x[1],x[2]
        if re.search(r'class="(fv|end)"|data-recommendations',tag): return x[0]
        h=re.search(r'<h2[^>]*>(.*?)</h2>',rest,re.S)
        if not h: return x[0]
        i=re.search(r' id="([^"]+)"',tag)
        if not i: n+=1; tag=tag[:-1]+f' id="s{n}">'; i=re.search(r' id="([^"]+)"',tag)
        items.append((i[1],re.sub(r'<[^>]+>','',h[1]))); return tag+rest
    s=re.sub(r'(<section[^>]*>)(.*?</section>)',sub,s,flags=re.S)
    if len(items)<6: return s
    t='<details class="toc"><summary>この記事の目次（'+str(len(items))+'項目）</summary><ol>'+''.join(f'<li><a href="#{a}">{b}</a></li>' for a,b in items)+'</ol></details>\n'
    f=re.search(r'<section class="fv".*?</section>\n?',s,re.S); return s[:f.end()]+t+s[f.end():]
def check_tags(slugs):
    """A8とGoogle広告の計測タグが全ページにそろっているか。足りないものを返す。"""
    ng=[]; js=(D/'tracking.js').read_text(encoding='utf-8')
    if not re.search(r'awId:\s*"AW-\d+"',js): ng.append('tracking.js: Google広告のタグIDがない')
    for k,(mat,_) in A8.items():
        if f'match: "{mat.split("+")[1]}"' not in js: ng.append(f'tracking.js: {k} の成果送信がない')
    if 'AW-' not in (D/'index.html').read_text(encoding='utf-8'): ng.append('トップ: Google広告のタグがない')
    # GA4は tools/set_ga4.py で、トップと tracking.js の両方に同じIDを入れる
    sub=re.search(r'ga4Id:\s*"([^"]*)"',js)[1]; home=re.search(r"gtag\('config','(G-[A-Z0-9]+)'\)",(D/'index.html').read_text(encoding='utf-8'))
    if sub!=(home[1] if home else ''): ng.append('GA4: トップと下層ページで測定IDが違う（tools/set_ga4.py で入れ直す）')
    for g in slugs:
        s=(D/g/'index.html').read_text(encoding='utf-8')
        if '<script src="/tracking.js" defer></script>' not in s: ng.append(f'{g}: Google広告のタグ（tracking.js）がない')
        for mat in set(re.findall(r'px\.a8\.net/svt/ejp\?a8mat=([\w+]+)',s)):
            if f'0.gif?a8mat={mat}' not in s: ng.append(f'{g}: A8の計測画像がない（{mat}）')
    return ng
def page(m,body):
    e=html.escape; url=f'{BASE}/{m["slug"]}/'; y,mo,d=map(int,m['updated'].split('-'))
    cta=link('myvision',m['cta'],small='MyVision・求職者は無料・オンライン可')
    used=['myvision']+[k for k in('axis','assign') if '{{'+k in body]
    body=re.sub(r'\{\{(myvision|axis|assign):(.*?)\}\}',lambda x:link(x[1],x[2],'lk'),body)
    faq=''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in m['faq'])
    rel=''.join(f'<li><a href="{h}"><b>{t}</b>{s}</a></li>' for h,t,s in m['related'])
    pts=''.join(f'<li>{a}<b>{b}</b></li>' for a,b in m['points'])
    cat=next(c for c in cats() if c['id']==m['cat'])
    ld=[{"@context":"https://schema.org","@type":"Article","headline":m['h1'],"description":m['desc'],"datePublished":m['published'],"dateModified":m['updated'],"mainEntityOfPage":url,"author":{"@type":"Organization","name":SITE,"url":BASE+"/"},"publisher":{"@type":"Organization","name":SITE}},
        {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":SITE,"item":BASE+"/"},{"@type":"ListItem","position":2,"name":cat['title'],"item":f"{BASE}/articles/#{cat['id']}"},{"@type":"ListItem","position":3,"name":m['short'],"item":url}]}]
    i=m['img']
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(m['title'])}｜{SITE}</title><meta name="description" content="{e(m['desc'])}（PR）"><link rel="canonical" href="{url}"><script src="/tracking.js" defer></script><link rel="stylesheet" href="/kit.css?v={CSSV}"><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script></head><body class="ar">
<p class="pr">広告｜本ページはアフィリエイト広告（PR）を含みます</p>
{top()}<main>
<section class="fv" id="fv"><div class="w hero"><div><p class="upd"><a href="/articles/#{cat['id']}">{cat['title']}</a>　{y}年{mo}月{d}日更新</p><h1>{m['h1']}</h1><p>{m['lead']}</p></div><img src="/img/s/{i[0]}" alt="" width="{i[1]}" height="{i[2]}"><div style="grid-column:1/-1"><ul class="pts">{pts}</ul><p class="n">{m['points_note']}</p>{cta}</div></div></section>
{body.strip()}
<section id="myvision"><div class="w"><h2>{m['mv_h2']}</h2><p>{m['mv_p']}</p>{FIRM}<h3>最初は、こう聞けば大丈夫</h3><div class="say"><img src="/img/s/phone_w.png" alt="" width="200" height="317" loading="lazy"><p>{m['ask']}</p></div>{link('myvision',m['cta'],small='MyVision・面談だけでもOK')}</div></section>
<section class="pale" id="faq"><div class="w"><h2>よくある質問</h2>{faq}</div></section>
<section id="next"><div class="w"><h2>{m['next_h2']}</h2><ul class="al">{rel}</ul></div></section>
<section class="end"><div class="w"><h2>{m['end_h2']}</h2><p>{m['end_p']}</p>{link('myvision',m['cta'],small='MyVision・求職者は無料')}<p class="n" style="margin:0;text-align:center">開いただけでは登録になりません。合わなそうなら、そのまま閉じて大丈夫です。</p></div></section></main>
<footer><div class="w"><nav><a href="/">3社の比較</a><a href="/case-interview-support/">ケース面接の対策</a><a href="/articles/">記事一覧</a></nav><div class="n"><p>書いている人：私は日系メーカーからBig 4に転職しました。MyVision、ASSIGN、AXISは、転職のときに3社とも使いました。{m.get('writer_note','')}</p><p>このページは広告を含み、申し込みに応じて報酬を受け取る場合があります。募集の条件や各社の内容は変わるので、申し込む前に公式サイトで確認してください。</p><p>出典（{y}年{mo}月{d}日に確認）：{m['sources']}。イラスト：ソコスト</p></div></div></footer>{''.join(f'<img class="px" width="1" height="1" src="https://{A8[k][1]}.a8.net/0.gif?a8mat={A8[k][0]}" alt="">' for k in used)}<div class="st" id="st">{link('myvision',m['cta'],'')}</div><script>(function(){{var s=document.getElementById("st"),f=document.querySelector(".fv"),e=document.querySelector(".end");function u(){{s.classList.toggle("on",f.getBoundingClientRect().bottom<0&&e.getBoundingClientRect().top>innerHeight)}}addEventListener("scroll",u,{{passive:true}});u()}})();</script></body></html>'''
def main():
    lm={}
    for f in sorted(C.glob('*.html')):
        a,b=f.read_text(encoding='utf-8').split('<!--body-->',1); m=json.loads(a); m['slug']=f.stem
        (D/f.stem).mkdir(exist_ok=True); (D/f.stem/'index.html').write_text(add_toc(page(m,b)),encoding='utf-8'); lm[f.stem]=m['updated']
    cs=cats(); p=D/'articles/index.html'; s=p.read_text(encoding='utf-8')
    toc=''
    for n,c in enumerate(cs):
        li=''.join(f'<li><a href="/{x[0]}/"><b>{x[1]}</b>{x[2]}</a></li>' for x in c['items'])
        toc+=f'<section{" class=\"pale\"" if n%2 else ""} id="{c["id"]}"><div class="w"><h2>{c["title"]}</h2><p>{c["lead"]}</p><ul class="al">{li}</ul></div></section>\n'
    s=re.sub(r'<!--toc-->.*?<!--/toc-->',lambda _:'<!--toc-->\n'+toc+'<!--/toc-->',s,flags=re.S); p.write_text(s,encoding='utf-8')
    # すべての下層ページのヘッダーと、サイトマップ
    slugs=[x[0] for c in cs for x in c['items']]
    for g in list(dict.fromkeys(slugs))+['articles']:
        q=D/g/'index.html'; s=q.read_text(encoding='utf-8')
        s=re.sub(r'<div class="top">.*?</div></div>(<nav class="gn".*?</nav>)?',lambda _:top(),s,count=1,flags=re.S)
        if g!='articles' and not (C/f'{g}.html').exists(): s=add_toc(s)
        s=re.sub(r'/kit\.css(\?v=\w+)?"',f'/kit.css?v={CSSV}"',s).replace('コンサル転職比較ナビ',SITE); q.write_text(s,encoding='utf-8')
    sm=(D/'sitemap.xml').read_text(encoding='utf-8')
    old=dict(re.findall(r'<loc>'+re.escape(BASE)+r'/([^<]*?)/?</loc>(?:<lastmod>([\d-]+)</lastmod>)?',sm)); old.update(lm)
    if lm: old['articles']=max(lm.values())
    for g in slugs: old.setdefault(g,'')
    out='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for g,d in old.items(): out+=f'  <url><loc>{BASE}/{g+"/" if g else ""}</loc>{f"<lastmod>{d}</lastmod>" if d else ""}</url>\n'
    (D/'sitemap.xml').write_text(out+'</urlset>\n',encoding='utf-8')
    missing=[g for g in slugs if not (D/g/'index.html').exists()]; print('built',list(lm),'missing',missing); ng=check_tags(list(dict.fromkeys(slugs))+['articles']); print('計測タグ',ng or 'OK（A8・Google広告とも全ページ）')
    if missing or ng: raise SystemExit(1)
if __name__=='__main__': main()
