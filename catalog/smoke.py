"""Optional headless integration test. Requires Python Playwright and Chromium."""
import shutil
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def check_cast(page):
    for slug in ('nova','orbit','vesper','elias-renn'):
        page.select_option('#category',label='Robots' if slug=='vesper' else 'Characters')
        page.click(f'[data-asset="{slug}"]')
        page.wait_for_selector('#player:visible')
        page.wait_for_selector('#notice',state='hidden')
        expected = {'Idle','Run','Signal','Walk'}
        if slug == 'elias-renn':
            expected = {'Idle','Run','Walk','LookAround','Talk','Examine','Terminal',
                        'Sit','Stand','Concern','Surprise'}
        assert set(page.locator('#clip option').all_text_contents()) == expected
        page.select_option('#clip',label='Walk')
        page.click('[data-level="0"]')
        page.wait_for_selector('#notice',state='hidden')
        assert page.get_attribute('.model-link','href')==f'/{slug}/exports/{slug.title()}-LOD0.glb'
        assert page.locator('#clip option:checked').inner_text()=='Walk'
        page.screenshot(path=Path('build')/f'{slug}-desktop.png')
        page.set_viewport_size({'width':390,'height':840})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.screenshot(path=Path('build')/f'{slug}-mobile.png',full_page=True)
        page.set_viewport_size({'width':1120,'height':690})
        page.click('#film')
        page.wait_for_function("document.querySelector('video').readyState>=2")


def check(browser, url):
    errors = []
    page = browser.new_page(viewport={'width':1120, 'height':690})
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(90000)
    page.goto(url)
    assert page.request.get(url+'README.md').status == 404
    assert page.request.head(url+'kestrel.zip').status == 200
    assert page.request.get(url+'kestrel/previews/turntable.mp4',
                            headers={'Range':'bytes=0-99'}).status == 206
    page.wait_for_selector('#player:visible')
    assert page.locator('#clip option').count() == 18
    page.select_option('#category',label='Robots')
    page.click('[data-asset="strider-06"]')
    page.wait_for_function("document.querySelectorAll('#clip option').length===17")
    assert page.locator('[data-level]').count() == 1
    assert page.get_attribute('.model-link','href') == '/strider-06/exports/Strider06.glb'
    page.select_option('#clip',label='Wave')
    page.screenshot(path=Path('build')/'strider-desktop.png')
    page.set_viewport_size({'width':390,'height':840})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=Path('build')/'strider-mobile.png',full_page=True)
    page.set_viewport_size({'width':1120,'height':690})
    page.click('#film')
    page.wait_for_function("document.querySelector('video').readyState>=2")
    page.select_option('#category',label='Animals')
    page.click('[data-asset="bay-horse"]')
    page.wait_for_function("document.querySelectorAll('#clip option').length===7")
    page.select_option('#clip',label='Gallop')
    page.click('[data-level="2"]')
    page.wait_for_selector('#player:visible')
    assert page.locator('#clip option:checked').inner_text()=='Gallop'
    page.screenshot(path=Path('build')/'bay-desktop.png')
    page.set_viewport_size({'width':390,'height':840})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=Path('build')/'bay-mobile.png',full_page=True)
    page.set_viewport_size({'width':1120,'height':690})
    page.click('#film')
    page.wait_for_function("document.querySelector('video').readyState>=2")
    assert not page.is_visible('#which')
    check_cast(page)
    for slug,category in [('iris','Robots'),('cobra-alpine','Aircraft'),('f22-afterrain','Aircraft')]:
        page.select_option('#category',label=category)
        page.click(f'[data-asset="{slug}"]')
        names=['Hover','Drift','Interface'] if slug=='iris' else ['In Place','Flight']
        page.wait_for_selector('#notice',state='hidden')
        assert page.locator('#clip option').all_text_contents()==names
        assert page.locator('[data-level]').count()==2
        assert page.locator('#detail a[href$=".png"]').count()==3
        for clip in names:
            page.select_option('#clip',label=clip)
        for n in (0,1):
            page.click(f'[data-level="{n}"]')
            page.wait_for_selector('#notice',state='hidden')
            assert page.locator('#clip option:checked').inner_text()==names[-1]
            assert page.get_attribute('.model-link','href').endswith(f'-LOD{n}.glb')
            page.locator('#time').evaluate('e=>{e.value=.8;e.dispatchEvent(new Event("input"))}')
            page.wait_for_timeout(500)
            page.screenshot(path=Path('build')/f'{slug}-{n}.png')
        page.click('#film')
        page.wait_for_function("document.querySelector('video').readyState>=2")
        page.click('#model')
        assert page.get_attribute('.download','href')==f'/{slug}.zip'
    page.select_option('#category',label='Props')
    page.click('[data-asset="m4-studio"]')
    page.click('[data-render="1"]')
    page.wait_for_function("document.querySelector('#still').naturalWidth===3840")
    assert page.get_attribute('.download','href')=='/m4-studio.zip'
    page.screenshot(path=Path('build')/'m4-catalog.png')
    page.select_option('#category','')
    page.click('[data-asset="kestrel"]')
    page.wait_for_selector('#player:visible')
    page.fill('#query','impeller')
    assert page.locator('[data-asset="kestrel"]').count() == 1
    assert page.locator('[data-asset="ford-bronco-dr"]').count() == 0
    page.fill('#query','')
    page.select_option('#clip',label='Rotors')
    page.click('#play')
    page.eval_on_selector('#time', "el=>{el.value=.6;el.dispatchEvent(new Event('input'))}")
    assert '0.60 / 1.00' in page.inner_text('#clock')
    page.click('#wire')
    page.click('[data-piece="0"]')
    page.wait_for_selector('#notice',state='hidden')
    assert not page.is_visible('#player')
    page.click('[data-level="3"]')
    page.wait_for_selector('#player:visible')
    page.click('#wire')
    page.click('#film')
    page.wait_for_function("document.querySelector('video').readyState>=2")
    page.select_option('#which','turntable')
    page.wait_for_function("document.querySelector('video').readyState>=2")
    for name in ('ford-bronco-dr','red-canyon'):
        page.click('[data-asset="'+name+'"]')
        page.wait_for_selector('#player:visible')
        page.click('#play')
        page.click('#home')
        assert page.locator('#clip option').count()==1
        page.screenshot(path=Path("build")/(name+"-catalog.png"))
        print('Loaded', name, flush=True)
    local = [a for a in page.request.get(url+'assets').json() if 'template' in a]
    if local:
        item = local[0]
        page.fill('#query', item['title'])
        page.click('[data-asset="'+item['asset']+'"]')
        page.wait_for_selector('#player:visible')
        assert page.locator('#clip option').count() == len(item['clips'])
        assert page.get_attribute('.download','href') == '/'+item['asset']+'.zip'
        print('Loaded local build', item['asset'],flush=True)
    page.set_viewport_size({'width':390,'height':840})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors,errors
    page.close()
    page = browser.new_page()
    page.add_init_script("HTMLCanvasElement.prototype.getContext=()=>null")
    page.goto(url)
    page.wait_for_selector('text=3D requires WebGL 2')
    page.click('#film')
    page.wait_for_function("document.querySelector('video').readyState>=2")
    assert page.get_attribute('.download','href')=='/kestrel.zip'
    page.close()


if __name__ == '__main__':
    Path('build').mkdir(exist_ok=True)
    proc = subprocess.Popen([sys.executable,Path(__file__).with_name('server.py'),'--port','0'],
                            stdout=subprocess.PIPE,text=True)
    try:
        url = proc.stdout.readline().strip().rstrip('/') + '/'
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                         args=['--enable-unsafe-swiftshader'])
            check(browser,url)
            browser.close()
            print('Catalog checks passed')
    finally:
        proc.terminate()
        proc.wait()
