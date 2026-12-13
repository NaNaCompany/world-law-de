"""Build additive original German snapshots from reviewed retained fragments."""
from pathlib import Path
from source_projection import escape
import hashlib,json,re,subprocess,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];BASE='https://nanalab.kr/world-law-de/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def sha(b):return hashlib.sha256(b).hexdigest()
registry=load(ROOT/'content/documents.json');documents=registry['documents'];release=load(ROOT/'content/release.json')
assert len(documents)==registry['totalDocuments'] and len({d['id'] for d in documents})==len(documents)
# The parent pins this first100-record snapshot. Never replace its bytes during expansion.
initial_catalog_path=ROOT/'catalog-shards/de-initial-20261213-batch1.json'
initial_catalog_sha256='67ccf15dcd9fa8b305767a181aa20021fbaa867e22f2634e3ea2eb9734c94943'
assert initial_catalog_path.is_file() and sha(initial_catalog_path.read_bytes())==initial_catalog_sha256,'The initial catalog snapshot must remain immutable'
initial_catalog=load(initial_catalog_path)
assert initial_catalog['totalDocuments']==100 and initial_catalog['documents']==documents[:100],'Every initial source record must remain an unchanged prefix'
new_shard=load(ROOT/'catalog-shards/de-20261213-batch2.json')
assert new_shard['documents']==documents[100:600] and new_shard['totalDocuments']==500,'The separately reviewed500-record shard must remain exact'
assert sha((ROOT/'catalog-shards/de-initial-20261213-batch1.json').read_bytes())=='67ccf15dcd9fa8b305767a181aa20021fbaa867e22f2634e3ea2eb9734c94943','Previously published catalog bytes must remain immutable'
assert sha((ROOT/'catalog-shards/de-20261213-batch2.json').read_bytes())=='164504c67fa1aced9ff06b92c898c43b692cae35a88160261d2d30ea91ce2565','Previously published catalog bytes must remain immutable'
latest_shard=load(ROOT/'catalog-shards/de-20261213-batch3.json')
assert latest_shard['totalDocuments']==500 and latest_shard['documents']==documents[600:1100],'Latest reviewed500-record shard must remain exact'
assert sha((ROOT/'catalog-shards/de-20261213-batch3.json').read_bytes())=='8040f088e7baeea84d4c88d577b8eedb188ad337873afbabf724bb1d71b815b1','Previously published third catalog bytes must remain immutable'
latest_fourth=load(ROOT/'catalog-shards/de-20261213-batch4.json')
assert latest_fourth['totalDocuments']==500 and latest_fourth['documents']==documents[1100:1600],'Fourth reviewed500-record shard must remain exact'
assert sha((ROOT/'catalog-shards/de-20261213-batch4.json').read_bytes())=='c299d9ffd7f1d892e33cd34098ead0519c39f07afa8ba92794b3cc5dfa5d3c41'
assert sha((ROOT/'content/semantic-layout-review.json').read_bytes())=='e135d1f72a5d5e3dc82a8a04919e23cd310c3763aa03155cd664cdb23d813ba8'
corrections=load(ROOT/'catalog-shards/de-rendering-v2-20261213.json');assert corrections['totalDocuments']==12 and corrections['documents']==documents[1600:1612] and corrections['newLegalAmendments']==0
assert sha((ROOT/'catalog-shards/de-rendering-v2-20261213.json').read_bytes())=='45ca312dc955eac7cfe582713c881e47ad2fa013b5cf290eea1bcfedf3d13fe0'
assert sha((ROOT/'content/semantic-layout-review-batch5.json').read_bytes())=='d45f254c2d0a3d191ddebb89b0eef3483f216972a532834ef8332f1df4f9f593'
fifth=load(ROOT/'catalog-shards/de-20261213-batch5.json');assert fifth['totalDocuments']==500 and fifth['documents']==documents[1612:2112]
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
languages={'ko':('', '독일 법령'),'en':('en/','German legislation'),'zh':('zh/','德国法规'),'es':('es/','Legislación alemana'),'de':('de/','Deutsche Gesetze')}
def page(title,canonical,lang,body):
    head=prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(canonical,quote=True)).replace('__LANG__',lang)
    return head+'<main>'+body+'</main>'+suffix
pending={}
for d in documents:
    assert d['documentLanguage']=='de' and d['repository']=='world-law-de' and d['canonicalUrl']==BASE+d['localPath']
    body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'].encode('utf-8');assert sha(body)==d['structuredRendering']['htmlSha256']
    details={'Source':d['sourcePage'],'Edition':d['revisionIdentifier'],'XML build date':d['sourceBuildDate'],'Retrieved':d['retrievedAt'],'Ausfertigung (execution, not commencement)':d['originalExecutionDate'],'Commencement':'Not independently resolved','Edition status':'Official-portal non-authentic consolidation; current/historical legal force not independently certified','Source XML SHA-256':d['sourceSha256'],'Retained text SHA-256':d['textSha256']}
    if d.get('originalExecutionDateRaw')=='0000-00-00':details['Ausfertigung (execution, not commencement)']='Not supplied; source placeholder0000-00-00, not a real date'
    if d.get('parentSourceRelationship'):
        relation=d['parentSourceRelationship'];details['Parent source / adoption']=relation['sourcePage'];details['Current official related section']=relation['currentOfficialSectionUrl'];details['Parent relationship limits']=relation['notice']
    if d.get('renderingRevision'):
        revision=d['renderingRevision'];details['Processing revision']='Corrected text-only rendering v2; not a legal amendment';details['Unchanged official source edition']=d['originalSourceRevisionIdentifier'];details['Earlier rendering']=revision['previousCanonicalUrl'];details['Processing corrected at (not a legal date)']=revision['processingCorrectedAt']
    metadata='<dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v,quote=True)+'">Official source</a>' if k in ['Source','Parent source / adoption','Current official related section','Earlier rendering'] else escape(v))+'</dd>' for k,v in details.items())+'</dl>'
    article='<article lang="de" class="law-document"><p class="kind">'+escape(d['kind'])+'</p><h1>'+escape(d['title'])+'</h1><p class="scope">'+escape(d['versionLabel'])+'</p>'+metadata+body.decode('utf-8')+'</article>'
    footer='<footer><p>Partial unofficial text reproduction. Figures, tables, formulas, external files and source editorial notes are omitted at their source positions. Consult the full official source before relying on the text.</p><p class="attribution">Source: Gesetze im Internet (BMJV / BfJ). XML transformed into text by NaNa Law Library. Legislative wording: <a href="'+d['rightsUrl']+'">UrhG §5(1)</a>. Referenced private standards remain subject to §5(3). <a href="https://www.gesetze-im-internet.de/hinweise.html">Official edition and reuse guidance</a>. No government endorsement.</p><a href="'+BASE+'">German legislation</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></footer>'
    if d['kind']=='official-source-heading':
        footer='<footer><p>Factual official-source title, edition and citation metadata only. The source XML supplies no normative body. No missing railway-rule, agreement or protocol wording is reproduced, translated or reconstructed; underlying text rights, legal form and current force are not certified.</p><p class="attribution">Source: <a href="'+d['sourcePage']+'">Gesetze im Internet (BMJV / BfJ)</a>. Factual metadata transformed by NaNa Law Library. <a href="https://www.gesetze-im-internet.de/hinweise.html">Official source and processing guidance</a>. Editorial notes are excluded. No government endorsement.</p><a href="'+BASE+'">German source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></footer>'
    html=page(d['title'],d['canonicalUrl'],'de',article+footer)
    target=ROOT/d['localPath'];target.parent.mkdir(exist_ok=True)
    if target.exists() and target.read_bytes()!=html.encode('utf-8'):
        rtk=r'C:\Users\needl\Documents\Codex\tools\rtk\v1.0.1\rtk.exe'
        git=[rtk,'bypass','git','-c','safe.directory='+ROOT.as_posix()]
        head=subprocess.check_output(git+['rev-parse','HEAD'],cwd=ROOT).decode('utf-8').strip()
        previous=subprocess.check_output(git+['ls-tree','-r','--name-only','HEAD','--','world-laws/'],cwd=ROOT)
        assert head==release['firstBaseCommit'] and not previous,'An existing committed immutable law page would change'
    pending[d['localPath']]=html
groups={}
for d in documents:groups.setdefault((d['lawIdentifier'],d['sourceSha256']),[]).append(d)
assert len(groups)==2100
preferred=[next((d for d in reversed(group) if d.get('renderingRevision')),group[0]) for group in groups.values()]
items=''
for group in groups.values():
    current=next((d for d in reversed(group) if d.get('renderingRevision')),group[0])
    archives=''.join('<a href="'+d['canonicalUrl']+'">Earlier rendering (before ASCII-layout correction)</a>' for d in group if d['id']!=current['id'])
    items+='<li><div class="document"><a class="document-link" lang="de" href="'+current['canonicalUrl']+'">'+escape(current['title'])+'</a><p class="edition">'+escape(current['versionLabel'])+'</p>'+archives+'<a href="'+current['sourcePage']+'">Official source</a></div></li>'
navigation='<nav class="country-nav">'+''.join('<a href="'+BASE+path+'" lang="'+language+'">'+label+'</a>' for language,(path,label) in languages.items())+'</nav>'
for language,(path,label) in languages.items():
    body='<h1>'+label+'</h1>'+navigation+'<p class="scope">'+str(len(groups))+' official-source snapshots;12 additive corrected text-only renderings, with earlier rendering links preserved. No new legal amendments are asserted. Factual-only headings and source excerpts are labelled individually. Non-authentic official-portal consolidations; text only and partial reproduction. Actual edition build and retrieval dates retained. No national completeness or legal-force certification. Editorial notes, figures, tables, formulas and external files omitted with position notices.</p><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a></p><section><h2>Deutschland · Germany</h2><ol>'+items+'</ol></section><footer>Source: <a href="https://www.gesetze-im-internet.de/">Gesetze im Internet</a>. Legislative wording under <a href="https://www.gesetze-im-internet.de/urhg/__5.html">UrhG §5(1)</a>; original source and processing notices retained on every document. Interface language does not change the original German wording.</footer>'
    pending[path+'index.html']=page(label,BASE+path,language,body)
for relative,html in pending.items():
    target=ROOT/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(html,encoding='utf-8',newline='\n')
save(ROOT/'additions-catalog.json',registry);save(ROOT/'document-manifest.json',registry)
urls=[BASE+path for path,_ in languages.values()]+[d['canonicalUrl'] for d in documents]
assert len(urls)==len(set(urls)) and len(urls)<=50000
xml='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(url)+'</loc></url>\n' for url in urls)+'</urlset>\n'
(ROOT/'sitemap.xml').write_text(xml,encoding='utf-8',newline='\n')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: '+BASE+'sitemap.xml\n',encoding='utf-8',newline='\n')
counts={'localSourceDocuments':len(groups),'localRenderingSnapshots':len(documents),'correctedRenderingSnapshots':12,'distinctOfficialLawIdentifiers':len({d['lawIdentifier'] for d in documents}),'localNormativeBodyDocuments':sum(not d.get('officialSourceExcerpt',False) for d in preferred),'sourceExcerptDocuments':sum(bool(d.get('officialSourceExcerpt')) for d in preferred),'factualHeadingDocuments':sum(d['kind']=='official-source-heading' for d in preferred),'localLawDocuments':len(documents),'localHtmlPages':len(pending),'localCanonicalPages':len(pending),'sitemapUrls':len(urls)}
publication={'schemaVersion':1,'repository':'world-law-de','publicBase':BASE,'counts':counts,'asOf':release['asOf'],'languages':list(languages),'languagePaths':{key:value[0] for key,value in languages.items()},'scope':'Selected official-portal non-authentic consolidated legislative wording. Original German text, partial reproduction; no completeness, current legal-force or indexing certification.','textOnly':True,'pdfsProvided':False,'imagesProvided':False,'machineTranslation':False,'allFourPublisherIntegrationsInEveryHTML':True,'localPreviewGuardBeforeIntegrations':True,'sharedBookBanner':'https://nanalab.kr/src_cdn/banner/astra.js','sourceInventoryEntriesAtObservation':release['officialInventoryEntries']}
for name in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/name,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-de','pages':{name:sha(value.encode('utf-8')) for name,value in pending.items()},'counts':counts})
print(json.dumps({'builtHTML':len(pending),'lawDocuments':len(documents),'sitemapUrls':len(urls)}))
