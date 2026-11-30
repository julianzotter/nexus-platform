"""Real browser attempt; no security-policy bypass. Run only on permitted local hosts."""
import json,sys,tempfile,threading,secrets
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bridge import Server,MCP,ROOT,dumps,sha

def main():
    try:
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'control-data.json'; p.write_bytes(dumps({'schemaVersion':'4.2.0','asOf':'2025-01-01T00:00:00Z','projects':[{'id':'p','title':'Test project'}],'orders':[['TEST-01','P0','p','Synthetic Test','ID','ID','RED','NONE','next']]})); p.with_name(p.name+'.sha256').write_text(sha(p.read_bytes())+'  '+p.name)
            token=secrets.token_hex(32)
            with sync_playwright() as w:
                browser=w.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
                page=browser.new_page(accept_downloads=True);page.set_default_timeout(5000)
                page.goto((ROOT/'standalone_js_control_panel.html').as_uri(),wait_until='domcontentloaded',timeout=10000)
                page.locator('#fileInput').set_input_files(str(p));page.get_by_role('button',name='02 · Work Orders').click();page.locator('#orderRows').get_by_text('TEST-01',exact=True).wait_for();page.locator('#search').fill('not-found');assert 'TEST-01' not in page.locator('#orderRows').inner_text();page.locator('#search').fill('TEST-01');page.locator('#orderRows').get_by_text('TEST-01',exact=True).wait_for();browser.close()
                print(json.dumps({'status':'PASS','scope':'A file import/filter on Chromium only; B/C browser install not tested'}));return 0
    except Exception as e:
        message=str(e).splitlines()[0][:500];print(json.dumps({'status':'BLOCKED' if 'ERR_BLOCKED_BY_ADMINISTRATOR' in str(e) else 'FAIL_OR_RUNTIME_BLOCKED','detail':message,'scope':'A file navigation/import; no browser pass'}));return 2
if __name__=='__main__':sys.exit(main())
