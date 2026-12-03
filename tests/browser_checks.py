from playwright.sync_api import sync_playwright
import json,time,sys,pathlib
out=pathlib.Path(sys.argv[1]); phase=sys.argv[2]; results=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']); print(b.version)
 def run(id,fn):
  page=b.new_page(viewport={'width':1000,'height':800});page.goto('http://127.0.0.1:8000');page.wait_for_function("document.querySelector('#count').textContent.includes('Total')")
  try: data=fn(page);results.append(dict(id=id,status='Aprobado',observed=data))
  except Exception as e: results.append(dict(id=id,status='Fallido',observed=str(e)))
  finally: page.close()
 def create(pg,desc='Proyector sin imagen'):
  pg.locator('#location').fill('Aula 101');pg.locator('#description').fill(desc);pg.locator('#create').click()
 def check(pg,text): assert text in pg.locator('#list').inner_text(),text
 def s11(pg):
  create(pg);check(pg,'Folio 1 · Abierta');pg.screenshot(path=str(out/f'{phase}-CP11.png'),full_page=True);return 'Folio 1 Abierta visible'
 def s12(pg):
  create(pg,'corto');assert '10 a 200' in pg.locator('#message').inner_text();assert pg.locator('#list article').count()==0;return 'Rechazo sin registro'
 def s13(pg):
  create(pg);create(pg);pg.locator('#search').fill('2');assert pg.locator('#list article').count()==1;check(pg,'Folio 2');pg.reload();pg.wait_for_function("document.querySelector('#count').textContent.includes('2')");return 'Filtro correcto y 2 registros tras recarga'
 def s14(pg):
  create(pg)
  for role,button,status in [('mesa','Asignar','Asignada'),('tecnico','Resolver','Resuelta'),('supervisor','Cerrar','Cerrada')]:
   pg.locator('#role').select_option(role);pg.get_by_role('button',name=button).click();check(pg,status)
  pg.screenshot(path=str(out/f'{phase}-CP14.png'),full_page=True);return 'Abierta → Asignada → Resuelta → Cerrada'
 def perf(pg):
  times=[]
  for i in range(5):
   pg.locator('#location').fill('Aula 101');pg.locator('#description').fill('Proyector sin imagen');t=time.perf_counter();pg.locator('#create').click();check(pg,f'Folio {i+1}');times.append(round((time.perf_counter()-t)*1000,2))
  assert max(times)<=2000;return {'ms':times,'mean':round(sum(times)/5,2),'range':[min(times),max(times)]}
 def keyboard(pg):
  pg.locator('#role').focus();pg.keyboard.press('Tab');assert pg.locator('#location').evaluate('(x)=>x===document.activeElement');pg.keyboard.type('Aula 101');pg.keyboard.press('Tab');pg.keyboard.press('Tab');pg.keyboard.type('Proyector sin imagen');pg.keyboard.press('Tab');pg.keyboard.press('Enter');check(pg,'Folio 1');return 'Registro por teclado; no equivale a evaluación con personas'
 def xss(pg):
  create(pg,'<img src=x onerror=alert(1)>');check(pg,'<img src=x onerror=alert(1)>');assert pg.locator('#list img').count()==0;return 'Texto literal, sin nodo img'
 for id,fn in [('CP-11',s11),('CP-12',s12),('CP-13',s13),('CP-14',s14),('CP-18',perf),('CP-21',keyboard),('CP-22',xss)]:run(id,fn)
 b.close()
(out/f'{phase}-browser.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print(results)
