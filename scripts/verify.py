#!/usr/bin/env python3
"""Dependency-free verification of generated static pages and local links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree
import json

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[];self.ids=set();self.headings=0;self.title=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, f'Duplicate id: {a["id"]}'
            self.ids.add(a['id'])
        if tag=='h1':self.headings+=1
        if tag=='title':self.title=True
        for attr in ('href','src'):
            if attr in a:self.links.append(a[attr])

def verify():
    files=list(DIST.rglob('*.html')); pages={}
    expected=len(list((ROOT/'content/projects').glob('*.json')))+2
    assert len(files)==expected,(len(files),expected)
    for file in files:
        parser=Page();parser.feed(file.read_text());pages[file]=parser
        assert parser.headings==1 and parser.title,file
    checked=0
    for file,page in pages.items():
        for url in page.links:
            parts=urlsplit(url)
            if parts.scheme or parts.netloc:continue
            path=unquote(parts.path)
            target=(file.parent/path).resolve() if path else file
            if target.is_dir():target/= 'index.html'
            assert target.is_file(),(file,url,target)
            if parts.fragment and target in pages:assert parts.fragment in pages[target].ids,(file,url)
            checked+=1
    sitemap=ElementTree.parse(DIST/'sitemap.xml');assert len(sitemap.getroot())==expected-1
    contact=json.loads((ROOT/'content/contact.json').read_text())
    assert (DIST/contact['cv'].lstrip('/')).read_bytes().startswith(b'%PDF-')
    assert (DIST/'assets/social.png').is_file()
    assert not (DIST/'content').exists() and not (DIST/'scripts').exists()
    print(f'PASS: {expected} HTML pages, {checked} local links/anchors, sitemap, CV and social preview; build-only files excluded.')
if __name__=='__main__':verify()
