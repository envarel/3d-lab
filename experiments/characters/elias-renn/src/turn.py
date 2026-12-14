exec(open('polish.py').read())
import sys
k = sys.argv[-1]
s.camera = cams[k]
s.render.filepath = b.path.abspath(__import__('os').path.abspath('./output/' + k + '.png'))
if k in ['Turn', 'Portrait']:
    s.render.resolution_x = 3510
b.ops.render.render(write_still=True)
