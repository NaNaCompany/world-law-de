"""Validate every generated route and independently reproject the private official XML."""
from pathlib import Path
from urllib.parse import urljoin,urlsplit,unquote
from html.parser import HTMLParser
from collections import Counter
import hashlib,json,re,sys,xml.etree.ElementTree as ET
from source_projection import render,verify_projection,xml_tree
from source_projection_v2 import render as render_v2,verify_projection as verify_v2
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-de/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
documents=load(ROOT/'content/documents.json')['documents'];assert documents
assert load(ROOT/'additions-catalog.json')['documents']==load(ROOT/'document-manifest.json')['documents']==documents
initial_path=ROOT/'catalog-shards/de-initial-20261213-batch1.json';assert sha(initial_path.read_bytes())=='67ccf15dcd9fa8b305767a181aa20021fbaa867e22f2634e3ea2eb9734c94943','Initial immutable source catalog changed'
initial=load(initial_path);assert initial['totalDocuments']==100 and initial['documents']==documents[:100]
new_part=load(ROOT/'catalog-shards/de-20261213-batch2.json');assert new_part['totalDocuments']==500 and new_part['documents']==documents[100:600]
assert sha((ROOT/'catalog-shards/de-initial-20261213-batch1.json').read_bytes())=='67ccf15dcd9fa8b305767a181aa20021fbaa867e22f2634e3ea2eb9734c94943','Previously published catalog bytes must remain immutable'
assert sha((ROOT/'catalog-shards/de-20261213-batch2.json').read_bytes())=='164504c67fa1aced9ff06b92c898c43b692cae35a88160261d2d30ea91ce2565','Previously published catalog bytes must remain immutable'
latest=load(ROOT/'catalog-shards/de-20261213-batch3.json');assert latest['totalDocuments']==500 and latest['documents']==documents[600:1100]
assert sha((ROOT/'catalog-shards/de-20261213-batch3.json').read_bytes())=='8040f088e7baeea84d4c88d577b8eedb188ad337873afbabf724bb1d71b815b1','Previously published third catalog bytes must remain immutable'
fourth=load(ROOT/'catalog-shards/de-20261213-batch4.json');assert fourth['totalDocuments']==500 and fourth['documents']==documents[1100:1600]
assert sha((ROOT/'catalog-shards/de-20261213-batch4.json').read_bytes())=='c299d9ffd7f1d892e33cd34098ead0519c39f07afa8ba92794b3cc5dfa5d3c41'
assert sha((ROOT/'content/semantic-layout-review.json').read_bytes())=='e135d1f72a5d5e3dc82a8a04919e23cd310c3763aa03155cd664cdb23d813ba8'
corrections=load(ROOT/'catalog-shards/de-rendering-v2-20261213.json');assert corrections['totalDocuments']==12 and corrections['documents']==documents[1600:1612] and corrections['newLegalAmendments']==0
assert sha((ROOT/'catalog-shards/de-rendering-v2-20261213.json').read_bytes())=='45ca312dc955eac7cfe582713c881e47ad2fa013b5cf290eea1bcfedf3d13fe0'
assert sha((ROOT/'content/semantic-layout-review-batch5.json').read_bytes())=='d45f254c2d0a3d191ddebb89b0eef3483f216972a532834ef8332f1df4f9f593'
fifth=load(ROOT/'catalog-shards/de-20261213-batch5.json');assert fifth['totalDocuments']==500 and fifth['documents']==documents[1612:2112]
pages=list(ROOT.rglob('*.html'));assert len(pages)==len(documents)+5
ids=set();versions=set();texts=set();canonical=set();links=0
landing_html=[(ROOT/(prefix+'index.html')).read_text(encoding='utf-8') for prefix in ['','en/','zh/','es/','de/']]
manifest=load(ROOT/'site-manifest.json');assert len(manifest['pages'])==len(pages)
for page in pages:
    relative=page.relative_to(ROOT).as_posix();raw=page.read_bytes();html=raw.decode('utf-8');assert sha(raw)==manifest['pages'][relative]
    expected=BASE+(relative.removesuffix('index.html') if relative.endswith('index.html') else relative)
    assert re.findall(r'<link\b[^>]*rel="canonical"[^>]*href="([^"]+)"',html)==[expected]
    assert expected not in canonical;canonical.add(expected)
    for tag in ['adsense','gtm','ga4-loader','ga4-config','gtm-noscript','cloudflare-fallback']:
        assert html.count('data-nana-publisher="'+tag+'"')==1,(relative,tag)
    for token in ['GTM-NV2WWQXB','G-2ZYSF0173P','ca-pub-9767176956440077','9f3423bb0d034d91bbe1a12afeff2429','https://nanalab.kr/src_cdn/banner/astra.js','https://nanalab.kr/apps/']:
        assert token in html,(relative,token)
    guard=html.index('data-nana-local-guard');assert guard<html.index('https://nanalab.kr/src_cdn/banner/astra.js') and guard<html.index('data-nana-publisher="adsense"')
    assert all(value in html[:html.index('data-nana-publisher="adsense"')] for value in ['localhost','127','file:','Content-Security-Policy','connect-src'])
    assert not re.search(r'<(?:img|svg|picture|table|math|object|embed|video|audio|canvas)\b',html,re.I)
    assert not re.search(r'<meta[^>]+name="(?:robots|googlebot)"[^>]+content="[^"]*noindex',html,re.I)
    assert '\ufffd' not in html
    for article in re.findall(r'<article\b[^>]*>(.*?)</article>',html,re.S):
        assert not re.search(r'<script\b|\son[a-z]+\s*=|(?:href|src)="(?:javascript|data):',article,re.I)
    for href in re.findall(r'(?:href|src)="([^"]+)"',html):
        u=urlsplit(urljoin(expected,href.replace('&amp;','&')))
        if u.netloc=='nanalab.kr' and u.path.startswith('/world-law-de/'):
            path=unquote(u.path[len('/world-law-de/'):]);path+='index.html' if not path or path.endswith('/') else ''
            assert (ROOT/path).is_file(),(relative,path);links+=1
byid={d['id']:d for d in documents}
for d in documents:
    if d.get('renderingRevision'):
        previous=byid[d['renderingRevision']['previousDocumentId']]
        for field in ['lawIdentifier','sourceSlug','sourceSha256','archiveSha256','sourcePage','sourceData','retrievedAt','originalExecutionDate','sourceBuildDate','rights','rightsUrl']:assert d[field]==previous[field]
        assert d['editionIntent']=='rendering-correction' and not d['renderingRevision']['newLegalAmendment'] and d['originalSourceRevisionIdentifier']==previous['revisionIdentifier'] and d['renderingRevision']['reviewSha256']=='e135d1f72a5d5e3dc82a8a04919e23cd310c3763aa03155cd664cdb23d813ba8'
    assert d['id'] not in ids;ids.add(d['id'])
    version=(d['lawIdentifier'],d['revisionIdentifier']);assert version not in versions;versions.add(version)
    assert d['textSha256'] not in texts;texts.add(d['textSha256'])
    assert d['country']=='DE' and d['documentLanguage']=='de' and d['kind'] in ['act','ordinance','official-notice','official-decree','ordinance-annex','statutory-bylaw','official-procedural-rule','official-procedural-annex','official-source-heading','official-state-agreement']
    assert d['canonicalUrl']==BASE+d['localPath'] and d['localPath']=='world-laws/'+d['id']+'.html'
    assert d['sourcePage']=='https://www.gesetze-im-internet.de/'+d['sourceSlug']+'/'
    assert d['sourceData']==d['sourcePage']+'xml.zip'
    assert d['effectiveDate'] is None and not d['authoritativePromulgatedOriginal'] and d['historicalEditionStatus']=='not-independently-resolved'
    assert d['sourceReuseReview']['sourceSha256']==d['sourceSha256']
    if d['kind']=='official-source-heading':
        assert d['sourceReuseReview']['policy']=='factual-bibliographic-data-only' and d['retainedStatutoryBodyNonWhitespaceCharacters']==0 and d['officialSourceExcerpt'] and d['underlyingFullTextPending']
        assert 'no normative body' in (ROOT/d['localPath']).read_text(encoding='utf-8')
    else:assert d['sourceReuseReview']['policy']=='UrhG-5-1'
    if d['kind'] in ['official-procedural-rule','official-procedural-annex']:assert d['sourceLawTypeReview']['evidence']
    if d['kind'] in ['ordinance-annex','statutory-bylaw','official-procedural-annex']:
        assert d['sourceLawTypeReview']['evidence'] and d['parentSourceRelationship']['sourcePage'].startswith('https://www.gesetze-im-internet.de/')
        assert d['parentSourceRelationship']['notice'] in (ROOT/d['localPath']).read_text(encoding='utf-8')
    html=(ROOT/d['localPath']).read_text(encoding='utf-8');body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html']
    assert html.count(body)==1 and html.count('<article ')==1 and sha(body.encode('utf-8'))==d['structuredRendering']['htmlSha256']
    for landing in landing_html:assert landing.count('href="'+d['canonicalUrl']+'"')==1
locations=[x.text for x in ET.parse(ROOT/'sitemap.xml').findall('{*}url/{*}loc')]
assert len(locations)==len(set(locations))<=50000 and set(locations)==canonical
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text(encoding='utf-8')
private=0;leaves=0;omissions=0
if len(sys.argv) in [2,3]:
    task=Path(sys.argv[1]).resolve();receipts=load(task/'source-receipts.json');review=load(task/'source-review.json')
    assert review['passed'] and review['allReviewedCandidateMaterialReuseApproved'] and len(review['documents'])==500 and len(documents)==2112
    originals={r['slug']:r for r in receipts['documents']}
    reviewed={d['id']:{k:v for k,v in d.items() if k!='fragmentFile'} for d in review['documents']}
    selected=[d for d in documents if d['id'] in reviewed]
    assert len(selected)==len(originals)==len(reviewed)==500 and all(d==reviewed[d['id']] for d in selected),'Every new public record must exactly match the reviewed source plan'
    for d in selected:
        r=originals[d['sourceSlug']];raw=(task/'sources'/d['sourceSlug']/r['xml']['file']).read_bytes();assert sha(raw)==d['sourceSha256']==r['xml']['sha256']
        assert d['retrievedAt']==r['retrievedAt'] and sha((task/'sources'/d['sourceSlug']/r['zip']['file']).read_bytes())==d['archiveSha256']
        source=ET.fromstring(raw);tree=xml_tree(source);body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html']
        if d.get('semanticLayoutReview'):generated,text,structure,excluded=render_v2(tree,d['sourcePage'],d['semanticLayoutReview']);proof=verify_v2(tree,body,d['semanticLayoutReview'])
        else:generated,text,structure,excluded=render(tree,d['sourcePage']);proof=verify_projection(tree,body)
        assert generated==body and structure==d['structuredRendering'] and excluded==d['omissions'] and proof==d['projection']
        assert d['title']==''.join(source.find('norm/metadaten/langue').itertext()) and d['sourceBuildDate']==source.attrib['builddate']
        assert (d.get('originalExecutionDateRaw') or d['originalExecutionDate'])==source.findtext('norm/metadaten/ausfertigung-datum')
        leaves+=proof['retainedLeaves'];omissions+=proof['outermostOmissions'];private+=1
    # A text mutation and source-attribute mutation must each fail independent projection.
    d=next(x for x in selected if x.get('semanticLayoutReview'));raw=(task/'sources'/d['sourceSlug']/'source.xml').read_bytes();tree=xml_tree(ET.fromstring(raw));fragment=load(ROOT/'content/bodies'/(d['id']+'.json'))['html']
    mutated,n=re.subn(r'(<span data-dl="\d+">)',r'\1CORRUPTED',fragment,count=1);assert n==1
    try:verify_v2(tree,mutated,d['semanticLayoutReview'])
    except AssertionError:pass
    else:raise AssertionError('Corrupt statutory text accepted')
    mutated=fragment.replace('data-da="','data-da="CORRUPTED',1)
    try:verify_v2(tree,mutated,d['semanticLayoutReview'])
    except (AssertionError,json.JSONDecodeError):pass
    else:raise AssertionError('Corrupt source attributes accepted')
result={'passed':True,'documents':len(documents),'htmlPages':len(pages),'sitemapUrls':len(locations),'internalLinksChecked':links,'privateSourcesRechecked':private,'retainedLeaves':leaves,'omittedSubtrees':omissions,'allFourPublisherTagsAndNoscript':True,'localGuardBeforeNetworkScripts':True,'corruptTextAndAttributesRejected':bool(private),'nationalCompletenessCertified':False,'legalForceCertified':False}
if len(sys.argv) in [2,3]:
    evidence=Path(sys.argv[2]).resolve() if len(sys.argv)==3 else Path(sys.argv[1]).resolve()
    assert not evidence.is_relative_to(ROOT) and '.tools' in evidence.parts,'Keep private validation evidence outside the public repository'
    (evidence/'source-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(result))
