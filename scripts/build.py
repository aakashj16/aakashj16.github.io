#!/usr/bin/env python3
"""Build the portfolio from CMS-managed JSON. Python 3.10+, no dependencies."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit, quote
from xml.sax.saxutils import escape as xml_escape
import json, re, shutil, tempfile

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'content'
DIST = ROOT / 'dist'

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def e(value):
    return escape(str(value), quote=True)

def p(value):
    return '<p>' + e(value).replace('\n', '<br>') + '</p>'

def template(name):
    return (ROOT / 'templates' / name).read_text(encoding='utf-8')

def https(value):
    parts = urlsplit(value)
    if parts.scheme != 'https' or not parts.netloc or parts.username or parts.password:
        raise ValueError(f'Expected HTTPS URL: {value}')
    return value

def read_cv(value):
    if not value.startswith('/documents/'):
        raise ValueError('CV must be a PDF selected from Documents in Pages CMS.')
    relative = Path(value.lstrip('/'))
    path = ROOT / relative
    if path.resolve().parent != (ROOT / 'documents').resolve() or path.suffix.lower() != '.pdf' or not path.is_file() or not path.read_bytes().startswith(b'%PDF-'):
        raise ValueError('Select an existing PDF directly inside documents/.')
    return relative, path

site, home, about, expertise, contact = (load(CONTENT / f'{key}.json') for key in ('site','home','about','expertise','contact'))
base = https(site['site_url']).rstrip('/')
if urlsplit(base).query or urlsplit(base).fragment:
    raise ValueError('Site URL must not have a query or fragment.')
projects = []
for path in (CONTENT / 'projects').glob('*.json'):
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', path.stem):
        raise ValueError(f'Use a lowercase hyphenated filename for {path.name}.')
    c = load(path)
    if not isinstance(c['order'], int) or c['order'] < 1:
        raise ValueError(f'Order must be a positive integer: {path.name}')
    projects.append((path.stem, c))
projects.sort(key=lambda item: (item[1]['order'],item[0]))
if not projects:
    raise ValueError('At least one case study is required.')
cv_rel, cv_path = read_cv(contact['cv'])
if not re.fullmatch(r'[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+', contact['email']):
    raise ValueError('Invalid email address.')
for k in ('linkedin','github'):
    https(contact[k])

def footer(next_link=''):
    right = next_link or '<span>' + e(site['footer_note']) + '</span>'
    return f'<footer><span>© {e(site["copyright_year"])} {e(site["name"])}</span>{right}</footer>' 

def page(title, description, relative, body, prefix='', main_id='main-content', noindex=False):
    canonical = base + '/' + relative
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><meta name="theme-color" content="#0c1320">
<title>{e(title)}</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{e(canonical)}"><meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(canonical)}"><meta property="og:image" content="{e(base+'/assets/social.png')}"><meta name="twitter:card" content="summary_large_image">{ '<meta name="robots" content="noindex">' if noindex else ''}
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/styles.css"></head><body><a class="skip-link" href="#{main_id}">Skip to content</a><header><div class="shell nav"><a class="brand" href="{prefix}index.html#home">{e(site['wordmark'])}<span class="accent">.</span></a><nav aria-label="Main navigation"><a href="{prefix}index.html#home">Home</a><a href="{prefix}index.html#work">Work</a><a href="{prefix}index.html#about">About</a><a href="{prefix}index.html#contact">Contact</a></nav></div></header>{body}</body></html>'''

def card(slug,c,i):
    tags=''.join(f'<span class="tag">{e(t)}</span>' for t in c['tags'])
    return f'''<article class="project"><div class="top"><span class="accent">{e(c['category'].upper())}</span><span>{i:02d}</span></div><h3>{e(c['title'])}</h3>{p(c['intro'])}<div class="project-impact"><small>Business impact</small>{e(c['impact'])}</div><div class="tags">{tags}</div><a class="read" href="case-studies/{slug}/" aria-label="Read case study: {e(c['title'])}">Read case study <span aria-hidden="true">↗</span></a></article>'''

def contact_button(key,url,extra=''):
    return f'<a class="contactlink" href="{e(url)}" {extra}><span class="contact-top" aria-hidden="true">{template(key+"-icons.html")}</span><div><strong>{e(contact[key+"_label"])}</strong><span class="contact-desc">{e(contact[key+"_description"])}</span></div></a>'

def homepage():
    stats=''.join(f'<div class="stat"><strong>{e(x["value"])}</strong><span>{e(x["label"])}</span></div>' for x in home['stats'])
    cards=''.join(card(slug,c,i) for i,(slug,c) in enumerate(projects,1))
    bio=''.join(p(x) for x in about['paragraphs'])
    skills=''.join(f'<div><strong>{e(x["title"])}</strong>{p(x["description"])}</div>' for x in expertise['items'])
    buttons=contact_button('email','mailto:'+quote(contact['email'],safe='@+'))+contact_button('cv',quote(cv_rel.as_posix(),safe='/'),'download="Aakash_Sharma_CV.pdf"')+''.join(contact_button(k,contact[k],'target="_blank" rel="noopener noreferrer"') for k in ('linkedin','github'))
    body=f'''<main id="homeview"><div class="hero" id="home"><div class="shell heroin"><div><div class="eyebrow">{e(home['eyebrow'])}</div><div class="name">{e(site['name'])}</div><h1>{e(home['headline_first'])}<br>{e(home['headline_second'])} <span class="accent">{e(home['headline_accent'])}</span></h1><p class="intro">{e(home['intro'])}</p><div class="actions"><a class="primary" href="#work">{e(home['primary_label'])}</a><a class="secondary" href="#about">{e(home['secondary_label'])}</a></div></div>{template('hero.html')}</div></div><div class="shell"><div class="stats">{stats}</div><section id="work"><div class="eyebrow">01 / Portfolio</div><h2>{e(home['work_title'])}<span class="accent">.</span></h2><p class="sub">{e(home['work_intro'])}</p><div class="grid" id="projects">{cards}</div><p class="note">{e(home['work_note'])}</p></section><section id="about" class="about"><div><div class="eyebrow">02 / About me</div><h2>{e(about['title_first'])}<br>{e(about['title_second'])}<span class="accent">.</span></h2></div><div>{bio}<strong>{e(about['education'])}</strong></div></section><section id="expertise"><div class="eyebrow">03 / Expertise</div><h2>{e(expertise['title'])}<span class="accent">.</span></h2><div class="expertise">{skills}</div></section><div class="section-separator" aria-hidden="true"></div><section id="contact" class="contact"><div><div class="eyebrow">04 / Connect</div><h2>{e(contact['title'])}<span class="accent">.</span></h2><p class="sub">{e(contact['description'])}</p></div><div class="contactgrid">{buttons}</div></section>{footer()}</div></main>'''
    return page(site['seo_title'],site['seo_description'],'',body,main_id='homeview')

def part(n,label,title,body):
    return f'<section class="part"><div class="eyebrow">{n:02d} / {label}</div><h3>{title}</h3>{body}</section>'

def casepage(slug,c,i,next_slug):
    approach='<ul>'+''.join(f'<li>{e(x)}</li>' for x in c['approach'])+'</ul>'
    deep=''.join(f'<h4>{e(x["title"])}</h4>{p(x["description"])}' for x in c['deep'])
    sections=part(1,'Context','The business challenge',p(c['problem']))+part(2,'Contribution','My role',p(c['role']))+part(3,'Solution','The analytical approach',approach)+f'<details class="deep"><summary>Explore the deeper dive</summary><div class="deep-content">{deep}</div></details>'+part(4,'Illustration','How it works',f'<div class="example">{e(c["example"])}</div>')+part(5,'Outcomes','Business impact &amp; evidence',p(c['value']))+part(6,'Reflection','Key learning',p(c['learning']))
    next_link=f'<a class="accent" href="../{next_slug}/">Next case study →</a>'
    body=f'''<main class="shell" id="caseview"><div class="casehero"><a href="../../index.html#work" class="back">← Back to selected work</a><div class="eyebrow">{i:02d} / {e(c['category'])}</div><h1>{e(c['title'])}</h1>{p(c['intro'])}</div><div class="casemeta"><div><small>Organisation</small>{e(c['organisation'])}</div><div><small>Area of work</small>{e(c['area'])}</div></div><div class="casebody"><div class="impact-panel"><div class="eyebrow">Business impact · {e(c['status'])}</div>{p(c['impact'])}</div>{sections}<p class="note">High-level professional overview. Proprietary code, internal data, confidential metrics and implementation-specific rules are omitted. Examples are fictional.</p></div>{footer(next_link)}</main>'''
    return page(c['title']+' | '+site['name'],c['intro'],f'case-studies/{slug}/',body,'../../','caseview')

def write(root,relative,content):
    target=root/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content,encoding='utf-8')

def build():
    # Stage all output before replacing previous build, so invalid edits do not destroy it.
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        out=Path(temp)/'site';out.mkdir()
        shutil.copytree(ROOT/'assets',out/'assets')
        (out/cv_rel).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(cv_path,out/cv_rel)
        write(out,'index.html',homepage())
        urls=[base+'/']
        for i,(slug,c) in enumerate(projects):
            write(out,f'case-studies/{slug}/index.html',casepage(slug,c,i+1,projects[(i+1)%len(projects)][0]));urls.append(base+f'/case-studies/{slug}/')
        write(out,'404.html',page('Page not found | '+site['name'],'Page not found.','404.html',f'<main class="shell" id="main-content"><section><h1>Page not found<span class="accent">.</span></h1><p>This page may have moved.</p><a class="primary" href="{e(base)}/">Return to portfolio</a></section>{footer()}</main>',prefix=base+'/',noindex=True))
        write(out,'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+xml_escape(url)+'</loc></url>' for url in urls)+'</urlset>\n')
        write(out,'robots.txt',f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n')
        write(out,'.nojekyll','')
        if DIST.exists(): shutil.rmtree(DIST)
        shutil.move(str(out),DIST)
    print(f'Built {len(projects)+2} pages in {DIST}')

if __name__=='__main__':
    build()
