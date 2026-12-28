#!/usr/bin/env python3
"""Code-only release guard; deliberately no upload, sign, deploy or network."""
import hashlib, json, re, pathlib, subprocess, zipfile, os, sys

CERT = '8f88a1b23cb800abfea8c8865e7f2b73ce8e5ff7b596f0e6397e489e1a6b9be4'
PACKAGE = 'com.portgamehub.android'
REPO = 'loudply0-eng/Port-Game-Hub'
OWNER = '277810005'
SHA = re.compile(r'[0-9a-f]{64}\Z')
COMMIT = re.compile(r'[0-9a-f]{40}\Z')
VERSION = re.compile(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def load(path):
    def pairs(items):
        d = {}
        for k,v in items:
            require(k not in d, 'Duplicate JSON key')
            d[k] = v
        return d
    return json.loads(pathlib.Path(path).read_text(), object_pairs_hook=pairs)

def version(v):
    require(isinstance(v,str) and VERSION.fullmatch(v), 'Noncanonical version')
    return tuple(map(int,v.split('.')))

def head(m):
    require(isinstance(m,dict) and set(m)=={'versionCode','versionName','apk','sha256'}, 'Invalid OTA head')
    c=m['versionCode']
    require(type(c) is int and 0<c<2100000000 and m['apk']==f'port-game-hub-{c}.apk', 'Bad live code/path')
    require(isinstance(m['sha256'],str) and SHA.fullmatch(m['sha256']), 'Bad live SHA')
    version(m['versionName'])
    return m

def intent(i,m,env):
    head(m)
    require(isinstance(i,dict) and set(i)=={'enabled','sourceSha','prior','versionName','versionCode'}, 'Bad release intent')
    require(i['enabled'] is True, 'RELEASE_INTENT_DISABLED')
    require(i['prior']==m, 'STALE_OTA_HEAD')
    v=i['versionName']; c=i['versionCode']; source=i['sourceSha']
    require(isinstance(source,str) and COMMIT.fullmatch(source), 'Source SHA missing')
    require(type(c) is int and m['versionCode']<c<2100000000 and version(v)>version(m['versionName']), 'Not strictly newer')
    for k,val in {'GITHUB_REPOSITORY':REPO,'GITHUB_ACTOR_ID':OWNER,'GITHUB_TRIGGERING_ACTOR_ID':OWNER,'GITHUB_REF':'refs/heads/main','GITHUB_REF_PROTECTED':'true','GITHUB_RUN_ATTEMPT':'1'}.items():
        require(env.get(k)==val,'Protected owner/main first attempt required: '+k)
    require(env.get('REVIEWED_SOURCE_SHA')==source,'Pinned reviewed source mismatch')
    return ('v'+v+'-portgamehub',f'port-game-hub-{c}.apk')

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):
            h.update(b)
    return h.hexdigest()

def signed(apk,i,apksigner,aapt):
    apk=pathlib.Path(apk)
    require(apk.is_file() and not apk.is_symlink() and 0<apk.stat().st_size<=1073741824,'Unsafe APK')
    expected=f'port-game-hub-{i["versionCode"]}.apk'
    require(apk.name==expected,'Unexpected APK name')
    out=subprocess.check_output([apksigner,'verify','--verbose','--print-certs',str(apk)],text=True)
    certs=re.findall(r'Signer #\d+ certificate SHA-256 digest: ([0-9A-Fa-f]{64})',out)
    require([x.lower() for x in certs]==[CERT],'Original certificate mismatch/multiple signers')
    badging=subprocess.check_output([aapt,'dump','badging',str(apk)],text=True)
    match=re.search(r"^package: name='([^']+)' versionCode='([^']+)' versionName='([^']+)'",badging,re.M)
    require(match is not None and match.groups()==(PACKAGE,str(i['versionCode']),i['versionName']),'Wrong app identity/version')
    with zipfile.ZipFile(apk) as z:
        names=z.namelist()
        for entry in ('lib/arm64-v8a/libuzdoom.so','assets/freedoom/freedoom2.wad'):
            require(names.count(entry)==1,'Required component missing or duplicated: '+entry)
        require(z.testzip() is None,'Bad ZIP CRC')
    d=digest(apk)
    side=apk.with_name(apk.name+'.sha256')
    with side.open('x') as f:f.write(f'{d}  {apk.name}\n')
    return d

if __name__=='__main__':
    if len(sys.argv)!=7:raise SystemExit('Usage: qualify.py intent.json live.json signed.apk apksigner aapt reviewed_sha')
    i=load(sys.argv[1]); m=load(sys.argv[2])
    env=dict(os.environ)
    # REVIEWED_SOURCE_SHA must come from a protected checkout verification, not user input.
    require(env.get('REVIEWED_SOURCE_SHA')==sys.argv[6],'Reviewed checkout evidence required')
    tag,name=intent(i,m,env)
    d=signed(sys.argv[3],i,sys.argv[4],sys.argv[5])
    print(json.dumps({'candidateTag':tag,'apk':name,'sha256':d,'status':'QUALIFIED_LOCAL_ONLY_NO_PUBLISH'}))
