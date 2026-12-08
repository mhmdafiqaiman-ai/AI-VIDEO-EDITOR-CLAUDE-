import json
h=open('anim_src.html').read().replace('__TIMELINE__',open('timeline.json').read()).replace('__JATA__',open('jata.b64').read().strip())
open('anim.html','w').write(h)
