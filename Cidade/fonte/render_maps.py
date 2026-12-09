from scene import *
import sys
which = sys.argv[1]
if which == 'brand': d = run_map(base_cfg(pr=4, style='cidade_style.json'), 'map_brand')
elif which == 'app': d = run_map(base_cfg(pr=4, style='app_style.json'), 'map_app')
elif which == 'mask': d = run_map(base_cfg(pr=2, style='mask_style.json'), 'map_mask')
print('done', which)
