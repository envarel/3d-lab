from pathlib import Path
src=Path('Build.py').read_text()
def sub(a,b):
 global src
 assert a in src,a
 src=src.replace(a,b)
sub("def bolt(c,d,r=3):","def bolt(c,d,r=3):\n if r<5:return")
sub(" u,v,d=basis(d);h=l*.5"," n=max(6,round(n*.65));be=0 if r<55 else be\n u,v,d=basis(d);h=l*.5")
sub(" a=l*.5;t=min(w", " n=max(2,round(n*.66)) if n<10 else max(6,round(n*.72))\n if w<19:be=0\n a=l*.5;t=min(w")
sub('def hose(points,r,m,n=10):','def hose(points,r,m,n=10):\n n=4 if r<4 else 6\n if len(points)>9:points=points[:-1:2]+[points[-1]]')
sub('segments=2 if b>=2.5 else 1','segments=1')
sub('for i in range(11):\n   t=i/10;r=48','for i in range(7):\n   t=i/6;r=48')
sub('for k in range(6):\n    f=k/5;angle','for k in range(4):\n    f=k/3;angle')
sub('range(66):\n  x,v,w=fn(i/65)','range(34):\n  x,v,w=fn(i/33)')
sub('Kestrel.glb','Kestrel_LOD1.glb')
sub("bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Kestrel.blend'))","pass")
exec(compile(src,'LOD1','exec'))
