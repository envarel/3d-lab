"""Install reviewed masters and rebuild the selected private kit from this checkout."""
import base64
import io
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

from PIL import Image, ImageDraw, ImageFont, ImageOps
import cast_manifest
import studio
from library import package

ROOT = Path.cwd()
STAGE = ROOT/'build/hq'
STILLS = STAGE/'clean'
VIDEO = STAGE/'video'
SOURCES = studio.STUDIOS | package.SOURCES
NAMES = {'nova':'Nova', 'orbit':'Orbit', 'vesper':'Vesper', 'strider-06':'Strider06',
         'm4-studio':'M4', 'bay-horse':'Bay-V', 'ford-bronco-dr':'Final',
         'red-canyon':'Bronco-Red-Canyon', 'kestrel':'Kestrel'}


def install(src,dst):
    if not dst.is_file():
        raise FileNotFoundError(dst)
    shutil.copyfile(src,dst)


def sheet(rows,cols,w,h,dest):
    sheet = Image.new('RGB',(cols*w,(len(rows)+cols-1)//cols*(h+50)), '#192023')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('DejaVuSans.ttf',26)
    for i,(file,label) in enumerate(rows):
        x,y = i%cols*w,i//cols*(h+50)
        with Image.open(file) as im:
            sheet.paste(ImageOps.pad(im,(w,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+20,y+h+8),label,font=font,fill='white')
    sheet.save(dest,quality=97,subsampling=0)


def horse(folder):
    exports = folder/'exports'
    views = folder/'previews/Views'
    angles = 'Left Near Front Far Right Quarter Rear Back Profile Portrait Blaze Cheek'.split()
    for file in views.glob('*.png'):
        install(STILLS/'Bay-III'/file.name,file)
    viewer = folder/'Angles.html'
    encoded = []
    for angle in angles:
        buf = io.BytesIO()
        with Image.open(views/(angle+'.png')) as im:
            im.save(buf, format='WEBP', quality=94)
        encoded.append('data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode('ascii'))
    html,count = re.subn(r'data:image/[^;]+;base64,[A-Za-z0-9+/=]+',
                         lambda _:encoded.pop(0),viewer.read_text())
    if count!=12 or len(html)>49*1024*1024:
        raise ValueError('Check embedded angles')
    viewer.write_text(html)
    for title,revision in [('Hero','III'),('Run','IV'),('Walk','IV')]:
        install(STILLS/('Bay-'+revision)/(title+'.png'),exports/(title+'.png'))
    sheet([(views/(n+'.png'),n) for n in angles],4,960,600,exports/'Views.jpg')
    sheet([(STILLS/rev/(angle+'.png'),rev+'   /   '+angle) for angle in ('Profile','Portrait','Left')
           for rev in ('Bay-II','Bay-III')],2,1600,1000,exports/'Comparison.jpg')
    poses = [(VIDEO/('Actions-'+clip+'.png'),clip) for clip in
             ('Idle','Walk','Trot','Canter','Gallop','Jump','Graze')]
    sheet(poses+[(exports/'Hero.png','Bay III   /   Cycles portrait')],2,1280,720,exports/'Poses.png')
    for name in ('Idle','Gallop'):
        install(VIDEO/('Actions-'+name+'.png'),exports/(name+'.png'))
    for name in ('Actions','Gallop','Orbit'):
        master = 'OrbitHorse' if name=='Orbit' else name
        install(VIDEO/(master+'.mp4'),exports/(name+'.mp4'))
    return exports/'Gallop.png'


def refresh(slug):
    folder = SOURCES[slug]
    name = NAMES[slug]
    exports = folder/'exports'
    for path in folder.rglob('*.blend'):
        install(STAGE/path.relative_to(ROOT),path)
    if slug=='bay-horse':
        cover = horse(folder)
    elif slug in studio.STUDIOS:
        for file in json.loads((folder/'studio.json').read_text())['renders']:
            install(STILLS/name/file,exports/file)
        if name in ('Nova','Orbit','Vesper'):
            install(VIDEO/(name+'.mp4'),exports/'Motion.mp4')
            cast_manifest.generate(name)
        elif name=='Strider06':
            install(VIDEO/'Strider.mp4',exports/'Motion.mp4')
        cover = exports/('Classic.png' if name=='M4' else 'Hero.png')
    else:
        for file in folder.rglob('*.mp4'):
            install(VIDEO/file.name,file)
        cover = STILLS/name/'Cover.png'
        if slug=='red-canyon':
            cover = STILLS/name/'Canyon-431.png'
            install(cover,ROOT/'renderers/red-canyon'/cover.name)
    if name not in ('Nova','Orbit','Vesper'):
        with Image.open(cover) as im:
            rgb = im.convert('RGB')
            if name=='Final':
                rgb = rgb.crop((384,240,3264,2160))
            card = ImageOps.contain(rgb,(1080,1080),Image.Resampling.LANCZOS)
            card.save(ROOT/'gallery'/(slug+'.webp'),quality=96)
    if slug in studio.STUDIOS:
        subprocess.run([sys.executable,'tools/studio.py',slug],check=True)
    else:
        # Preserve reviewed import formats, collision, LODs, clips and source textures.
        src = ROOT/'packages'/(slug+'.zip')
        package.check_zip(src)
        with tempfile.TemporaryDirectory(dir=STAGE) as tmp:
            with zipfile.ZipFile(src) as archive:
                archive.extractall(tmp)
            kit = Path(tmp)/slug
            (kit/'SHA256SUMS').unlink()
            install(folder/'blender'/(name+'.blend'),kit/(name+'.blend'))
            package.preview(kit)
            package.archive(kit,json.loads(src.with_suffix('.json').read_text()))
            install(Path(tmp)/src.name,src)


if __name__=='__main__':
    for slug in sys.argv[1:]:
        refresh(slug)
