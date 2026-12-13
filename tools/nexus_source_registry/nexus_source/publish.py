"""Review-only GitHub publication and private Google Drive multipart upload."""
import argparse
import base64
import json
import os
import re
import subprocess
import urllib.request
import uuid
from pathlib import Path
from .ssot import sha, pack, stable_read

ROOT=Path(__file__).resolve().parents[1]
ALLOW=('README.md','.gitignore','registry.cmd','schedule.ps1','nexus_source/__init__.py',
       'nexus_source/schema.sql','nexus_source/ssot.py','nexus_source/maintenance.py',
       'nexus_source/publish.py','nexus_source/slice.py','tests/test_registry.py')
PREFIX='tools/nexus_source_registry/'


def code():
    result={}
    for name in ALLOW:
        path=ROOT/name
        if not path.resolve().is_relative_to(ROOT) or path.is_symlink():
            raise ValueError('Unsafe source path')
        result[name]=stable_read(path)
    return result


def gh(endpoint, payload=None):
    cmd=['gh','api','--hostname','github.com',endpoint]
    if payload is not None:
        cmd+=['--method','POST','--input','-']
    res=subprocess.run(cmd,input=pack(payload).encode() if payload is not None else None,
                       capture_output=True,timeout=90,check=True)
    return json.loads(res.stdout)


def github(repo, branch, execute=False, pr=False):
    if not re.fullmatch(r'[\w.-]+/[\w.-]+',repo) or not re.fullmatch(r'nexus-registry-[a-zA-Z0-9-]+',branch):
        raise ValueError('Expected owner/repo and a fresh nexus-registry-* branch')
    files=code()
    manifest={PREFIX+n:sha(b) for n,b in files.items()}
    if not execute:
        return manifest
    base='repos/'+repo+'/'
    parent=gh(base+'commits/main')
    tree=gh(base+'git/trees',{'base_tree':parent['commit']['tree']['sha'],
             'tree':[{'path':PREFIX+n,'mode':'100644','type':'blob','content':b.decode('utf-8')} for n,b in files.items()]})
    commit=gh(base+'git/commits',{'message':'Add tested source registry and maintenance commands',
              'parents':[parent['sha']],'tree':tree['sha']})['sha']
    # Create a new ref only. Existing branches are never reset.
    gh(base+'git/refs',{'ref':'refs/heads/'+branch,'sha':commit})
    if gh(base+'git/ref/heads/'+branch)['object']['sha']!=commit:
        raise ValueError('Head mismatch')
    for path,expected in manifest.items():
        remote=gh(base+'contents/'+path+'?ref='+commit)
        if sha(base64.b64decode(remote['content']))!=expected:
            raise ValueError('Commit content mismatch')
    result={'commit':commit,'verified':len(files)}
    if pr:
        result['draft']=gh(base+'pulls',{'base':'main','head':branch,'draft':True,
            'title':'Source registry and read-only ledger import',
            'body':'Review the schema, snapshot and recovery workflow. No production data included.'})['html_url']
    return result


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def drive_request(path, body=None, content_type=None, raw=False):
    headers={'Authorization':'Bearer '+os.environ['NEXUS_DRIVE_ACCESS_TOKEN']}
    if content_type:
        headers['Content-Type']=content_type
    request=urllib.request.Request('https://www.googleapis.com/'+path,data=body,headers=headers)
    with urllib.request.build_opener(NoRedirect).open(request,timeout=90) as response:
        data=response.read()
    return data if raw else json.loads(data)


def drive(folder, path, execute=False):
    if not re.fullmatch('[a-zA-Z0-9_-]+',folder):
        raise ValueError('Invalid folder ID')
    data=stable_read(path)
    digest=sha(data)
    if not data or len(data)>5_000_000:
        raise ValueError('Single files up to 5 MB. Split larger backups externally.')
    name='nexus-'+digest+path.suffix
    if not execute:
        return {'name':name,'sha256':digest}
    api='drive/v3/files'
    meta=drive_request(api+'/'+folder+'?fields=id,mimeType,shared,ownedByMe,trashed')
    if (meta.get('shared') is not False or not meta.get('ownedByMe') or meta.get('trashed')
            or meta.get('mimeType')!='application/vnd.google-apps.folder'):
        raise ValueError('Requires a verified owner-private folder')
    from urllib.parse import urlencode
    if not re.fullmatch(r'[.][a-zA-Z0-9_-]+',path.suffix):
        raise ValueError('Unexpected suffix')
    query=urlencode({'q':f"'{folder}' in parents and name='{name}' and trashed=false",'fields':'files(id),nextPageToken'})
    found=drive_request(api+'?'+query)
    if found.get('nextPageToken') or len(found['files'])>1:
        raise ValueError('Ambiguous destination')
    if found['files']:
        fid=found['files'][0]['id']
    else:
        boundary=uuid.uuid4().hex
        header=pack({'name':name,'parents':[folder]})
        body=(f'--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{header}'
              f'\r\n--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n').encode()
        fid=drive_request('upload/'+api+'?uploadType=multipart&fields=id',
            body+data+f'\r\n--{boundary}--\r\n'.encode(),'multipart/related; boundary='+boundary)['id']
    if sha(drive_request(api+'/'+fid+'?alt=media',raw=True))!=digest:
        raise ValueError('Drive readback mismatch')
    return {'id':fid,'sha256':digest,'status':'VERIFIED'}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--execute',action='store_true')
    targets=parser.add_subparsers(dest='target',required=True)
    google=targets.add_parser('drive')
    google.add_argument('folder')
    google.add_argument('file',type=Path)
    git=targets.add_parser('github')
    git.add_argument('repo')
    git.add_argument('branch')
    git.add_argument('--pr',action='store_true')
    a=parser.parse_args()
    result=drive(a.folder,a.file,a.execute) if a.target=='drive' else github(a.repo,a.branch,a.execute,a.pr)
    print(pack(result))


if __name__=='__main__':
    main()
