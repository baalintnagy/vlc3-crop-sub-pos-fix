import json
import re
import sys
import zipfile
from io import BytesIO
from pathlib import Path
from lxml import etree
from PIL import Image

skin=Path(sys.argv[1])
root=Path(__file__).resolve().parents[4]
with zipfile.ZipFile(skin) as archive:
    doc=etree.fromstring(archive.read('theme.xml'),etree.XMLParser(resolve_entities=False,no_network=True))
    dtd=etree.DTD(str(root/'share/skins2/skin.dtd'))
    assert dtd.validate(doc),str(dtd.error_log)
    metadata=json.loads(archive.read('fullscreen-controls.json'))
    atlas=Image.open(BytesIO(archive.read('atlas.png')))
    sprites={item.get('id'):item for item in doc.findall('./Bitmap/SubBitmap')}
    layout=doc.find('./Window[@id="fullscreenController"]/Layout')
    assert layout.get('id')=='fullLayoutV2'
    ids=[part.split('-')[0] for part in metadata['toolbar'].split(';') if part]
    expected=[id for id in ids if metadata['templates'][id]['controls']]
    actual=[]
    identifiers=[]
    for element in layout:
        identifier=element.get('id','')
        if identifier: identifiers.append(identifier)
        match=re.fullmatch(r'fsc_(\d+)_(\d+)_(\d+)',identifier)
        if match and match[3]=='0':actual.append(match[1])
        if element.tag=='Text':
            assert element.get('focus')=='false','Overlay text must not intercept clicks'
        if element.tag in ('Button','Checkbox'):
            key=element.get('up',element.get('up1'))
            sprite=sprites[key]
            x=int(sprite.get('x'));y=int(sprite.get('y'))
            width=int(sprite.get('width'));height=int(sprite.get('height'))
            assert atlas.getpixel((x+width//2,y+height//2))[3]>0,'Button has no clickable center: '+identifier+' sprite='+key
            left=int(element.get('x'));top=int(element.get('y'))
            assert left>=0 and left+width<=int(layout.get('width'))
            assert top>=0 and top+height<=int(layout.get('height'))
    assert actual==expected,(actual,expected)
    assert len(identifiers)==len(set(identifiers)),'Duplicate control IDs'
    assert any(item.tag=='Slider' and item.get('value')=='time' for item in layout)
    assert any(item.tag=='Slider' and item.get('value')=='volume' for item in layout)
    # Validate semantic action names against the core's canonical action table.
    actions_source=(root/'src/misc/actions.c').read_text()
    for control in doc.iter():
        for value in control.attrib.values():
            for name in re.findall(r'vlc\.action\(([^)]+)\)',value):
                assert '"'+name+'"' in actions_source,'Unknown VLC action '+name
    print(json.dumps({'controls':actual,'width':int(layout.get('width')),'schema':'passed','clickBounds':'passed','ids':'unique','actions':'passed'}))
