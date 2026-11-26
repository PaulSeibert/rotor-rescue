import sys
from PIL import Image
import w4lib as L, w4scenes as SC
which = sys.argv[1]
if which == 'a':
    img, pl, i = SC.scene_a(0)
elif which == 'b':
    img, pl, i = SC.scene_b(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
elif which == 'c':
    img, pl, i = SC.scene_c(int(sys.argv[2]) if len(sys.argv) > 2 else 60)
else:
    img = SC.card()
Image.fromarray(img).resize((960, 768), Image.NEAREST).save('../out/_scene_%s.png' % which)
