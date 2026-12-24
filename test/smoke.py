from playwright.sync_api import sync_playwright
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
BASE='http://127.0.0.1:8765/'
# All off-origin requests blocked or mocked; no project/account writes.
MOCK = r'''
window.supabase={createClient(){
const user={id:'test-user',email:'test@example.test',user_metadata:{display_name:'Test Cook'}};
const session={user,access_token:'mock',refresh_token:'mock'};
const books=[
{id:'book-1',name:'Family Favorites',cookbook_type:'personal',owner_id:user.id},
{id:'book-2',name:'Weeknight Meals',cookbook_type:'shared',owner_id:user.id},
{id:'book-3',name:'Italian Classics',cookbook_type:'shared',owner_id:user.id}];
const recipes=[
{id:'recipe-1',title:'Sunday Ragù',owner_id:user.id,prep_time_minutes:15,cook_time_minutes:180,servings:6,created_at:'2026-12-01',updated_at:'2026-12-21'},
{id:'recipe-2',title:'Roasted Tomato Burrata',owner_id:user.id,prep_time_minutes:10,cook_time_minutes:15,servings:4,created_at:'2026-12-01',updated_at:'2026-12-20'},
{id:'recipe-3',title:'Classic Tiramisu',owner_id:user.id,prep_time_minutes:40,servings:8,created_at:'2026-12-01',updated_at:'2026-12-19'}];
let tables={cookbooks:books,cookbook_members:books.map(b=>({cookbook_id:b.id,role:'owner',user_id:user.id})),cookbook_recipes:recipes.map(r=>({recipe_id:r.id,cookbook_id:'book-1'})),recipes,recipe_ingredients:[{recipe_id:'recipe-1',ingredient_name:'2 tbsp olive oil',position:0}],recipe_steps:[{recipe_id:'recipe-1',instruction:'Warm the oil in a pan.',step_number:0},{recipe_id:'recipe-1',instruction:'Simmer the sauce.',step_number:1}],recipe_category_links:[{recipe_id:'recipe-1',recipe_categories:{name:'Main Courses'}},{recipe_id:'recipe-3',recipe_categories:{name:'Desserts'}}],recipe_favorites:[{recipe_id:'recipe-1'}],recipe_notes:[],recipe_tag_links:[],recipe_images:[],recipe_videos:[]};
return {auth:{getSession:async()=>({data:{session:window.__signedIn?session:null}}),onAuthStateChange:()=>({}),signInWithPassword:async()=>({data:{session}}),resetPasswordForEmail:async()=>({}),signUp:async()=>({data:{session:null}}),resend:async()=>({}),signOut:async()=>({})},from(name){let rows=tables[name]||[];return{select(){return this},eq(k,v){rows=rows.filter(x=>x[k]===v||x[k]===undefined);return this},in(k,v){rows=rows.filter(x=>v.includes(x[k]));return this},order(){return this},maybeSingle(){return Promise.resolve({data:rows[0]||null})},then(resolve){resolve({data:rows,error:null});}}},rpc:async()=>({data:[],error:null}),storage:{from(){return{}}}}
}};
'''
def run(browser, width,height,signed):
 ctx=browser.new_context(viewport={'width':width,'height':height},service_workers='block')
 ctx.add_init_script('window.__signedIn='+('true' if signed else 'false'))
 def route(r):
  u=r.request.url
  if u.startswith(BASE):r.continue_()
  elif 'cdn.jsdelivr.net' in u:r.fulfill(status=200,content_type='application/javascript',body=MOCK)
  elif 'workers.dev' in u:r.fulfill(status=200,content_type='application/json',body=json.dumps({'ok':True,'recipe':{'name':'Mock imported recipe','ingredients':['1 onion'],'instructions':['Chop onion.']}}))
  else:r.abort()
 ctx.route('**/*',route)
 p=ctx.new_page(); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(BASE)
 if not signed:
  p.locator('#signInBtn').wait_for(state='visible'); p.screenshot(path=str(ROOT/'test'/f'auth-{width}.png'),full_page=True)
  p.locator('#resetPasswordBtn').click()
  assert p.locator('#authTitle').inner_text()=='Reset your password'
  p.locator('#authBack').click()
  assert p.locator('#authTitle').inner_text()=='Welcome to the kitchen.'
 else:
  p.locator('.book-cover').first.wait_for();p.locator('.recipe').first.wait_for();p.screenshot(path=str(ROOT/'test'/f'home-{width}.png'),full_page=True)
  assert p.locator('.book-cover').count()==3
  assert p.locator('.recipe').count()==3
  p.locator('#searchInput').fill('Tiramisu')
  assert p.locator('.recipe').count()==1
  p.locator('#clearFilters').click();assert p.locator('.recipe').count()==3
  p.locator('.recipe').first.click();p.locator('#detail').wait_for(state='visible')
  p.locator('.ingredient input').check();p.screenshot(path=str(ROOT/'test'/f'detail-{width}.png'))
  p.get_by_text('Start cooking →').click();assert 'Warm the oil' in p.locator('#cookContent').inner_text()
  p.get_by_role('button',name='Next step').click();assert 'Simmer' in p.locator('#cookContent').inner_text()
  p.locator('[data-close="cooking"]').click()
  p.locator('[data-tab="favorites"]').click();assert p.locator('.recipe').count()==1
  p.locator('[data-tab="home"]').click();p.locator('#allCookbooks').click()
  assert p.locator('#bookList .bookrow').count()==3
  p.locator('[data-tab="home"]').click()
  p.locator('[data-cookbook="book-2"]').click()
  p.wait_for_timeout(500);assert p.locator('#bookSelect').input_value()=='book-2'
  p.locator('[data-tab="import"]').click();p.locator('[data-mode="website"]').click()
  p.locator('#importUrl').fill('https://example.test/recipe');p.locator('#importUrlBtn').click()
  p.wait_for_function("document.getElementById('name').value==='Mock imported recipe'")
  p.locator('[data-close="editor"]').click()
  p.locator('[data-tab="account"]').click();assert p.locator('#accountName').inner_text()=='Test Cook'
  p.locator('[data-close="accountSheet"]').click()
 assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),f'Horizontal overflow {width}'
 assert not errors,errors
 print(f'PASS {width}x{height} '+('signed-in' if signed else 'auth'))
 ctx.close()
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for w,h in [(1440,900),(390,844),(320,720)]:
  for signed in [False,True]:run(b,w,h,signed)
 b.close()
