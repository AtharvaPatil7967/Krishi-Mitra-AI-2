"""Verify the CPU wheel digests against distributor links and query upstream OSV records."""
import json,re,sys,urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin,urlsplit,unquote,parse_qs

class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':self.links.append(dict(attrs).get('href',''))

def main(path):
    report=json.loads(Path(path).read_bytes());queries=[];results=[]
    for item in report['install']:
        name=item['metadata']['name'].lower();version=item['metadata']['version']
        if name not in ('torch','torchvision'):continue
        download=item['download_info'];filename=unquote(urlsplit(download['url']).path.split('/')[-1])
        index=f'https://download.pytorch.org/whl/cpu/{name}/'
        parser=Links();parser.feed(urllib.request.urlopen(index,timeout=30).read().decode())
        hashes={parse_qs(urlsplit(link).fragment).get('sha256',[''])[0] for link in parser.links
                if unquote(urlsplit(link).path.split('/')[-1])==filename}
        actual=download['archive_info']['hashes']['sha256']
        if actual not in hashes:raise ValueError('Distributor hash unverified for '+name)
        results.append({'file':filename,'sha256':actual,'index':index})
        queries.append({'package':{'ecosystem':'PyPI','name':name},'version':version.split('+')[0]})
    if len(results)!=2:raise ValueError('Two CPU builds required')
    print(json.dumps(results),flush=True)
    req=urllib.request.Request('https://api.osv.dev/v1/querybatch',data=json.dumps({'queries':queries}).encode(),headers={'Content-Type':'application/json'})
    response=json.load(urllib.request.urlopen(req,timeout=30))
    if len(response['results'])!=2:raise ValueError('Incomplete advisory lookup')
    for q,r in zip(queries,response['results']):print(q['package']['name'],q['version'],[v['id'] for v in r.get('vulns',[])])
if __name__=='__main__':main(sys.argv[1])
