#!/usr/bin/env python3
"""Regenerate a flat APT repository from reviewed package metadata."""
from pathlib import Path
import json, hashlib, gzip, bz2, lzma, email.utils, datetime
ROOT=Path(__file__).resolve().parents[1]
rows=json.loads((ROOT/'catalog.json').read_text())
assert len({r['Package'] for r in rows})==len(rows)
for row in rows:
    assert row['Architecture']=='iphoneos-arm64e'
    assert row['Filename'].startswith('debs/roothide/')
    data=(ROOT/row['Filename']).read_bytes()
    row['Size']=str(len(data))
    for algorithm,key in [('md5','MD5sum'),('sha1','SHA1'),('sha256','SHA256')]:
        row[key]=hashlib.new(algorithm,data).hexdigest()
    for field in ['Icon','SileoDepiction','Depiction']:
        url=row.get(field,'')
        if url.startswith('https://ning682.github.io/'):
            assert (ROOT/url.split('https://ning682.github.io/',1)[1]).is_file(),url
    assert 'ning9527repo.github.io' not in '\n'.join(row.values()).lower()
text='\n\n'.join('\n'.join(k+': '+v for k,v in row.items()) for row in rows)+'\n\n'
data=text.encode()
(ROOT/'Packages').write_bytes(data)
(ROOT/'Packages.gz').write_bytes(gzip.compress(data,compresslevel=9,mtime=0))
(ROOT/'Packages.bz2').write_bytes(bz2.compress(data,compresslevel=9))
(ROOT/'Packages.xz').write_bytes(lzma.compress(data,preset=6))
release=['Origin: Ning源','Label: Ning源','Suite: stable','Version: 1.0','Architectures: iphoneos-arm64e','Components: main','Description: Ning源 · RootHide','Date: '+email.utils.format_datetime(datetime.datetime.now(datetime.timezone.utc),usegmt=True),'']
for alg,label in [('md5','MD5Sum'),('sha1','SHA1'),('sha256','SHA256')]:
    release.append(label+':')
    for name in ['Packages','Packages.gz','Packages.bz2','Packages.xz']:
        b=(ROOT/name).read_bytes();release.append(' '+hashlib.new(alg,b).hexdigest()+' '+str(len(b))+' '+name)
(ROOT/'Release').write_text('\n'.join(release)+'\n')
assert gzip.decompress((ROOT/'Packages.gz').read_bytes())==data
assert bz2.decompress((ROOT/'Packages.bz2').read_bytes())==data
assert lzma.decompress((ROOT/'Packages.xz').read_bytes())==data
print('VERIFIED',len(rows),'packages',len(data),'index bytes')
