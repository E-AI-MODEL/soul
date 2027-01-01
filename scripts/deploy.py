"""Cloudflare Pages Direct Upload, limited to the existing SOUL project.

Only a successful preview with the exact source SHA and dist digest can be
published to production. Never print the API token or short-lived upload JWT.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import time
import urllib.request
import urllib.error
import uuid

ROOT = Path(__file__).resolve().parents[1]
ACCOUNT = 'c9d2470dc9f4606c0e706862a64b5a91'
PROJECT = f'/accounts/{ACCOUNT}/pages/projects/soul'
BASE = 'https://api.cloudflare.com/client/v4'
PUB = 'https://soul.eaimodel.nl'
UUID = re.compile(r'^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$')
SHA = re.compile(r'^[a-f0-9]{40}$')
DIGEST = re.compile(r'^[a-f0-9]{64}$')

def request(path, token, *, method='GET', obj=None, body=None, content_type=None):
    if obj is not None:
        body = json.dumps(obj,separators=(',',':')).encode()
        content_type = 'application/json'
    headers = {'Authorization':f'Bearer {token}', 'Accept':'application/json'}
    if content_type: headers['Content-Type'] = content_type
    req = urllib.request.Request(BASE+path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req,timeout=90) as response:
            result = json.load(response)
    except urllib.error.HTTPError as ex:
        # Never echo HTTP response bodies or headers: tokens may be present.
        raise RuntimeError(f'Cloudflare HTTP {ex.code}: {method} {path}') from None
    if not result.get('success'):
        codes = [e.get('code') for e in result.get('errors',[])]
        raise RuntimeError(f'Cloudflare rejected {method} {path}, codes {codes}')
    # Asset registration acknowledges success without a result payload.
    if path == '/pages/assets/upsert-hashes' and method == 'POST' and 'result' not in result:
        return None
    if 'result' not in result:
        raise RuntimeError(f'Cloudflare omitted expected result: {method} {path}')
    return result['result']

def release_message(digest):
    if not DIGEST.fullmatch(digest): raise ValueError('Invalid dist digest')
    return 'SOUL dist sha256='+digest

def verify_preview(record, commit, digest):
    info=record.get('deployment_trigger',{}).get('metadata',{})
    if not (record.get('project_name')=='soul' and
            record.get('environment')=='preview' and
            record.get('latest_stage',{}).get('status')=='success' and
            info.get('commit_hash')==commit and
            info.get('commit_message')==release_message(digest)):
        raise ValueError('Preview is not a successful match for this commit and distribution')

def multipart(fields, files):
    boundary = 'soul-'+uuid.uuid4().hex
    output=[]
    for field,val in fields.items():
        output += [f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"\r\n\r\n'.encode(), str(val).encode(), b'\r\n']
    for name,value in files.items():
        output += [f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{name}"\r\nContent-Type: text/plain\r\n\r\n'.encode(), value, b'\r\n']
    output += [f'--{boundary}--\r\n'.encode()]
    return b''.join(output), 'multipart/form-data; boundary='+boundary

def chunks(items, size=100):
    for i in range(0,len(items),size): yield items[i:i+size]

def main():
    token=os.environ.get('CLOUDFLARE_API_TOKEN','')
    target=os.environ.get('SOUL_TARGET','preview')
    commit=os.environ.get('GITHUB_SHA','')
    ref=os.environ.get('GITHUB_REF','')
    digest=(ROOT/'dist.sha256').read_text().strip()
    if not token: raise RuntimeError('Missing soul-publish environment secret CLOUDFLARE_API_TOKEN')
    if ref!='refs/heads/main' or not SHA.fullmatch(commit) or target not in ('preview','production'):
        raise ValueError('Only manual main-branch releases are allowed')
    message=release_message(digest)
    project=request(PROJECT,token)
    if project.get('name')!='soul' or project.get('production_branch')!='main' or project.get('source') is not None:
        raise ValueError('Existing Direct Upload target does not match')
    if target=='production':
        preview=os.environ.get('SOUL_PREVIEW_ID','')
        if not UUID.fullmatch(preview): raise ValueError('Production needs an exact preview deployment UUID')
        verify_preview(request(f'{PROJECT}/deployments/{preview}',token),commit,digest)
    branch='main' if target=='production' else 'review-'+commit[:12]
    entries=json.loads((ROOT/'asset-manifest.json').read_text())
    manifest=json.loads((ROOT/'manifest.json').read_text())
    upload_token=request(PROJECT+'/upload-token',token)['jwt']
    keys=sorted(set(manifest.values()))
    by_key={e['key']:e for e in entries}
    for group in chunks(keys):
        missing=request('/pages/assets/check-missing',upload_token,method='POST',obj={'hashes':group})
        for key in missing:
            entry=by_key[key]
            p=(ROOT/'dist'/entry['path'].lstrip('/')).resolve()
            if not p.is_relative_to((ROOT/'dist').resolve()): raise ValueError('Invalid asset path')
            data=p.read_bytes()
            if hashlib.sha256(data).hexdigest()!=entry['sha256']: raise ValueError('Asset changed after validation')
            request('/pages/assets/upload',upload_token,method='POST',obj=[{'key':key,'value':base64.b64encode(data).decode(),'base64':True,'metadata':entry['metadata']}])
        request('/pages/assets/upsert-hashes',upload_token,method='POST',obj={'hashes':group})
        if request('/pages/assets/check-missing',upload_token,method='POST',obj={'hashes':group}):
            raise RuntimeError('Missing uploaded assets')
    special={p.name:p.read_bytes() for p in (ROOT/'dist').iterdir() if p.name in ('_headers','_redirects')}
    body,ctype=multipart({'branch':branch,'commit_hash':commit,'commit_message':message,'manifest':json.dumps(manifest,separators=(',',':'))},special)
    deployment=request(PROJECT+'/deployments',token,method='POST',body=body,content_type=ctype)
    depid=deployment['id']
    if not UUID.fullmatch(depid): raise ValueError('Invalid deployment ID returned')
    for _ in range(60):
        d=request(f'{PROJECT}/deployments/{depid}',token)
        status=d.get('latest_stage',{}).get('status')
        if status=='success': break
        if status in ('failure','canceled','cancelled'): raise RuntimeError(f'Deployment {depid}: {status}')
        time.sleep(3)
    else: raise RuntimeError(f'Deployment {depid} not yet verified; inspect dashboard before retrying')
    expected='production' if target=='production' else 'preview'
    if d.get('project_name')!='soul' or d.get('environment')!=expected:
        raise RuntimeError('Unexpected deployment target')
    info=d.get('deployment_trigger',{}).get('metadata',{})
    if info.get('commit_hash')!=commit or info.get('commit_message')!=message:
        raise RuntimeError('Cloudflare did not retain commit/digest metadata')
    if target=='production' and PUB not in d.get('aliases',[]):
        raise RuntimeError('Production alias was not confirmed')
    summary=f"SOUL {target} verified\n\n- Deployment: `{depid}`\n- Exact URL: {d['url']}\n- Source: `{commit}`\n- Distribution SHA256: `{digest}`\n"
    if target=='production': summary+='- Live: '+PUB+'\n'
    print(summary)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f: f.write(summary)

if __name__=='__main__': main()
