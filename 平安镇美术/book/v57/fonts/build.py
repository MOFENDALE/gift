"""Run with Python, fonttools + brotli and the upstream fonts in the directory supplied."""
from pathlib import Path
import sys
from hashlib import sha256
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

root = Path(__file__).resolve().parent
text = ''.join(p.read_text(encoding='utf8') for p in [root.parent/'product.js',root.parent/'experience.html',root.parent.parent/'v54'/'letters.js'])
for name, digest in [
    ('Kai', 'F4B8A34D1F838FE411540CB7C97B1C384AC9738A876C4104500BC42508B2312A'),
    ('Song','050080D9255A86808F2945BFFAC582B31EF32BC36411CE29563B4961670C66F9')
]:
    src = Path(sys.argv[1])/(name+'.ttf')
    assert sha256(src.read_bytes()).hexdigest().upper()==digest
    f=TTFont(src,recalcTimestamp=False)
    s=subset.Subsetter()
    s.populate(text=text+'欢喜平安岁岁常相见家人新年我的小院写年信拜年回礼来灯火镇金绣')
    s.subset(f)
    if 'fvar' in f:
        instantiateVariableFont(f,{'wght':630},inplace=True)
    for r in f['name'].names:
        if r.nameID in (1,3,4,6,16):
            r.string=('PinganProof'+name).encode(r.getEncoding())
    f.flavor='woff2'
    f.save(root/(name+'.woff2'))
