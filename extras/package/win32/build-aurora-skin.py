#!/usr/bin/env python3
"""Generate original VLC Skins2 artwork and a distributable Aurora Dark skin.

Run with Python 3 and Pillow: python build-aurora-skin.py --output-dir PATH
Artwork and this generator use VLC's GPL-2.0-or-later license.
"""
import argparse
import math
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image, ImageDraw, ImageFont, ImageFilter

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source-root', type=Path, default=Path(__file__).resolve().parents[3])
parser.add_argument('--output-dir', type=Path, required=True)
args = parser.parse_args()
root = args.source_root.resolve()
out = args.output_dir.resolve()
assets = root / 'share/skins2/aurora-dark'
assets.mkdir(parents=True, exist_ok=True)
out.mkdir(parents=True, exist_ok=True)
FONT = root / 'share/skins2/fonts/FreeSans.ttf'
S = 3
W, H = 1100, 730
FG = '#dce4ef'
MUTED = '#8995a8'
CYAN = '#68dcf5'
ORANGE = '#ff934f'
sprites = {}
theme = ET.Element('Theme', version='2.0', tooltipfont='defaultfont', magnet='12')
ET.SubElement(theme, 'ThemeInfo', name='Aurora Dark', author='VLC crop subtitle fix contributors')
ET.SubElement(theme, 'Font', id='body', file='FreeSans.ttf', size='12')
ET.SubElement(theme, 'Font', id='small', file='FreeSans.ttf', size='11')
ET.SubElement(theme, 'Font', id='title', file='FreeSans.ttf', size='13')

def canvas(w, h):
    im = Image.new('RGBA', (w*S, h*S), (0,0,0,0))
    return im, ImageDraw.Draw(im)

def box(coords): return tuple(int(v*S) for v in coords)
def line(d, points, fill, width=1):
    d.line([(int(x*S), int(y*S)) for x,y in points], fill=fill, width=max(1,int(width*S)), joint='curve')
def rounded(d, coords, fill, radius=8, outline=None, width=1):
    d.rounded_rectangle(box(coords), radius=int(radius*S), fill=fill, outline=outline, width=int(width*S))
def text(d, xy, label, size, color, anchor='mm'):
    d.text((int(xy[0]*S),int(xy[1]*S)), label, fill=color,
           font=ImageFont.truetype(str(FONT),int(size*S)), anchor=anchor)
def polygon(d, pts, fill): d.polygon([(int(x*S),int(y*S)) for x,y in pts], fill=fill)
def save(name, im):
    im = im.resize((im.width//S,im.height//S),Image.Resampling.LANCZOS)
    sprites[name] = im
    return name

def icon(d, kind, color, cx=22, cy=22):
    def l(p,w=1.6): line(d,[(cx+x,cy+y) for x,y in p],color,w)
    def p(v): polygon(d,[(cx+x,cy+y) for x,y in v],color)
    if kind=='play': p([(-4,-8),(8,0),(-4,8)])
    elif kind=='pause':
        for x in [-5,3]: rounded(d,(cx+x,cy-7,cx+x+3,cy+7),color,1)
    elif kind=='stop': rounded(d,(cx-6,cy-6,cx+6,cy+6),color,1.5)
    elif kind in ('previous','next'):
        flip=-1 if kind=='previous' else 1
        p([(flip*-6,-7),(flip*4,0),(flip*-6,7)])
        l([(flip*7,-7),(flip*7,7)],2)
    elif kind=='volume':
        p([(-9,-3),(-5,-3),(0,-7),(0,7),(-5,3),(-9,3)])
        d.arc(box((cx-1,cy-7,cx+10,cy+7)), -65,65, fill=color,width=2*S)
    elif kind=='mute':
        p([(-9,-3),(-5,-3),(0,-7),(0,7),(-5,3),(-9,3)])
        l([(4,-4),(11,4)]); l([(4,4),(11,-4)])
    elif kind=='open':
        l([(-8,6),(-8,-5),(-1,-5),(2,-2),(8,-2),(8,6),(-8,6)])
        l([(-7,1),(10,1),(7,7),(-8,7)])
    elif kind=='playlist':
        for y in [-5,0,5]:
            l([(-5,y),(8,y)]); l([(-9,y),(-8,y)],2)
    elif kind=='settings':
        for x, y in [(-6,-3),(0,4),(6,-1)]:
            l([(x,-8),(x,8)]); rounded(d,(cx+x-2,cy+y-2,cx+x+2,cy+y+2),'#141c28',1,color)
    elif kind=='fullscreen':
        for sx,sy in [(-1,-1),(1,-1),(-1,1),(1,1)]: l([(sx*3,sy*8),(sx*8,sy*8),(sx*8,sy*3)])
    elif kind=='shuffle':
        l([(-8,-5),(-4,-5),(5,5),(9,5)]); l([(-8,5),(-4,5),(0,0)])
        l([(3,-3),(5,-5),(9,-5)]); l([(6,-8),(9,-5),(6,-2)]); l([(6,2),(9,5),(6,8)])
    elif kind=='repeat':
        l([(-7,1),(-7,-5),(7,-5),(7,-1)]); l([(7,-1),(7,5),(-7,5)])
        l([(3,-8),(7,-5),(3,-2)]); l([(-3,2),(-7,5),(-3,8)])
    elif kind=='close': l([(-5,-5),(5,5)]); l([(-5,5),(5,-5)])
    elif kind=='minimize': l([(-5,3),(5,3)])
    elif kind=='maximize': l([(-5,-5),(5,-5),(5,5),(-5,5),(-5,-5)])
    elif kind=='resize': l([(-3,6),(6,-3)],1); l([(1,6),(6,1)],1)

def button_assets(name, kind=None, label=None, width=44, height=44, primary=False, active=False):
    for state in ['up','over','down']:
        im,d=canvas(width,height)
        hot=state!='up'
        accent=ORANGE if primary else CYAN
        color=accent if hot or active or primary else FG
        if hot:
            glow=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(glow)
            c=(255,145,73,125) if primary else (78,211,247,110)
            rounded(gd,(6,6,width-6,height-6),c,9)
            im=Image.alpha_composite(im,glow.filter(ImageFilter.GaussianBlur(5*S)));d=ImageDraw.Draw(im)
        bg='#4d3025' if primary else '#1a2433'
        if state=='down': bg='#47382b' if primary else '#203e4a'
        if label:
            if hot: rounded(d,(3,3,width-3,height-3),bg,5,accent)
            text(d,(width/2,height/2),label,12,color)
        else:
            rounded(d,(5,5,width-5,height-5),bg if hot or primary or active else '#151c27',9,
                    accent if hot else ('#73503a' if primary else '#273142'))
            icon(d,kind,color,width/2,height/2)
        save(name+'_'+state,im)

def image(parent, name, x,y,w,h, **kw):
    return ET.SubElement(parent,'Image',image=name,x=str(x),y=str(y),width=str(w),height=str(h),**kw)
def button(parent,name,x,y,action,tooltip='',**kw):
    return ET.SubElement(parent,'Button',id=parent.get('id','layout')+'_'+name,up=name+'_up',
                         over=name+'_over',down=name+'_down',x=str(x),y=str(y),action=action,tooltiptext=tooltip,**kw)
def toggle(parent,first,second,x,y,state,action1,action2,tip,**kw):
    return ET.SubElement(parent,'Checkbox',x=str(x),y=str(y),state=state,
        up1=first+'_up',over1=first+'_over',down1=first+'_down',
        up2=second+'_up',over2=second+'_over',down2=second+'_down',
        action1=action1,action2=action2,tooltiptext1=tip,tooltiptext2=tip,**kw)
def label(parent,value,x,y,w,font='body',color=FG,**kw):
    return ET.SubElement(parent,'Text',text=value,x=str(x),y=str(y),width=str(w),font=font,color=color,**kw)

# Chrome separates fixed-size controls from resizable background surfaces.
im,d=canvas(W,34); d.rectangle(box((0,0,W,34)),fill='#131923');line(d,[(0,0),(W,0)],'#354051');save('titlebar',im)
im,d=canvas(W,30); d.rectangle(box((0,0,W,30)),fill='#181f2a');line(d,[(0,29),(W,29)],'#2b3544');save('menubar',im)
im,d=canvas(W,528)
for y in range(528):
    v=int(11+7*abs(y-264)/264);d.line(box((0,y,W,y)),fill=(v,v+3,v+8),width=S)
save('stage',im)
im,d=canvas(W,138);d.rectangle(box((0,0,W,138)),fill='#131a25')
line(d,[(0,0),(W,0)],'#2d394b');line(d,[(0,113),(W,113)],'#222e3e');save('controls',im)
im,d=canvas(16,16);polygon(d,[(8,1),(14,13),(2,13)],ORANGE);line(d,[(4,9),(12,9)],'#fff0d9',2);save('brand',im)
im,d=canvas(250,185)
cx,cy=125,61
glow=Image.new('RGBA',im.size);gd=ImageDraw.Draw(glow);gd.ellipse(box((72,13,178,119)),fill=(247,124,57,18))
im=Image.alpha_composite(im,glow.filter(ImageFilter.GaussianBlur(14*S)));d=ImageDraw.Draw(im)
polygon(d,[(125,24),(158,99),(92,99)],'#f69451')
polygon(d,[(113,51),(137,51),(143,65),(107,65)],'#fff5e6')
polygon(d,[(101,80),(149,80),(155,94),(95,94)],'#fff5e6')
rounded(d,(87,99,163,108),'#d87b3e',4)
text(d,(125,139),'VLC media player',17,FG)
text(d,(125,166),'Drop a file to start playing',12,MUTED)
save('idle',im)
for name in ['play','pause','previous','next','stop','open','playlist','settings','fullscreen','volume','mute','shuffle','repeat']:
    button_assets(name,name,primary=name in ['play','pause'])
for name in ['shuffle','repeat','playlist']:
    button_assets(name+'_active',name,active=True)
for name in ['close','minimize','maximize']:
    button_assets(name,name,width=40,height=30)
for state in ['up','over','down']:
    im,d=canvas(16,16)
    if state!='up':
        d.ellipse(box((0,0,15,15)),fill=(104,220,245,65))
    d.ellipse(box((4,4,11,11)),fill=CYAN if state!='up' else '#c1cbd9')
    save('knob_'+state,im)
im,d=canvas(900,4);rounded(d,(0,0,899,3),'#334054',1);save('track',im)
im,d=canvas(20,20);icon(d,'resize','#566477',10,10);save('resize',im)
menus={
 'Media':[('Open file...', 'dialogs.fileSimple()'),('Open multiple files...', 'dialogs.file()'),('Open folder...', 'dialogs.directory()'),('Open disc...', 'dialogs.disc()'),('Open network stream...', 'dialogs.net()'),('-',None),('Quit','vlc.quit()')],
 'Playback':[('Play','vlc.play()'),('Pause','vlc.pause()'),('Stop','vlc.stop()'),('Previous','playlist.previous()'),('Next','playlist.next()'),('-',None),('Faster','vlc.faster()'),('Slower','vlc.slower()')],
 'Tools':[('Preferences...','dialogs.prefs()'),('Media information...','dialogs.fileInfo()'),('Messages...','dialogs.messages()'),('-',None),('Change skin...','dialogs.changeSkin()')],
 'View':[('Show playlist','queue.show()'),('Fullscreen','vlc.fullscreen()'),('Maximize','main.maximize()'),('Restore window','main.unmaximize()')],
 'Help':[('Aurora Dark - VLC 3.0.24','none'),('Crop subtitle position fix','none'),('-',None),('Media information...','dialogs.fileInfo()')]
}
for name,items in menus.items():
    popup=ET.SubElement(theme,'PopupMenu',id='menu'+name)
    for title,action in items:
        ET.SubElement(popup,'MenuSeparator') if action is None else ET.SubElement(popup,'MenuItem',label=title,action=action)

window=ET.SubElement(theme,'Window',id='main',x='150',y='100',dragdrop='true',playondrop='true')
layout=ET.SubElement(window,'Layout',id='mainLayout',width=str(W),height=str(H),minwidth='900',minheight='600')
image(layout,'titlebar',0,0,W,34,resize='scale',rightbottom='righttop',action='move',action2='main.maximize()')
image(layout,'menubar',0,34,W,30,resize='scale',rightbottom='righttop')
image(layout,'stage',0,64,W,528,resize='scale',rightbottom='rightbottom',action='move',action2='vlc.fullscreen()')
image(layout,'controls',0,592,W,138,resize='scale',lefttop='leftbottom',rightbottom='rightbottom')
image(layout,'brand',13,9,16,16)
label(layout,'VLC media player',38,10,280,'title')
label(layout,'AURORA DARK',440,11,160,'small','#7f95ad')
button(layout,'minimize',974,2,'vlc.minimize()','Minimize',lefttop='righttop',rightbottom='righttop')
button(layout,'maximize',1014,2,'main.maximize()','Maximize (View > Restore to restore)',lefttop='righttop',rightbottom='righttop')
button(layout,'close',1054,2,'vlc.quit()','Close',lefttop='righttop',rightbottom='righttop')
menu_x=8
for name in ['Media','Playback','Audio','Video','Subtitle','Tools','View','Help']:
    width={'Playback':84,'Subtitle':76}.get(name,64)
    key='label'+name
    button_assets(key,label=name,width=width,height=28)
    action={'Audio':'dialogs.audioPopup()','Video':'dialogs.videoPopup()','Subtitle':'dialogs.popup()'}.get(name,'menu'+name+'.show()')
    tip='Full VLC menu, including subtitle track selection' if name=='Subtitle' else name
    button(layout,key,menu_x,35,action,tip);menu_x+=width
image(layout,'idle',425,225,250,185,visible='vlc.isStopped',xkeepratio='true',ykeepratio='true')
ET.SubElement(layout,'Video',id='video',x='1',y='64',width='1098',height='528',rightbottom='rightbottom',autoresize='false',visible='not vlc.isStopped')
label(layout,'$T',20,607,74,color=MUTED,lefttop='leftbottom',rightbottom='leftbottom')
label(layout,'$D',1010,607,70,color=MUTED,alignment='right',lefttop='rightbottom',rightbottom='rightbottom')
image(layout,'track',100,615,900,4,resize='scale',lefttop='leftbottom',rightbottom='rightbottom')
ET.SubElement(layout,'Slider',id='seek',x='100',y='609',points='(0,8),(900,8)',up='knob_up',over='knob_over',down='knob_down',value='time',tooltiptext='$T / $D',lefttop='leftbottom',rightbottom='rightbottom')
toggle(layout,'play','pause',14,643,'vlc.isPlaying','vlc.play()','vlc.pause()','Play / pause',lefttop='leftbottom',rightbottom='leftbottom')
for name,x,action in [('previous',64,'playlist.previous()'),('stop',108,'vlc.stop()'),('next',152,'playlist.next()'),('fullscreen',210,'vlc.fullscreen()'),('playlist',254,'queue.show()'),('settings',298,'dialogs.prefs()'),('open',342,'dialogs.fileSimple()')]:
    button(layout,name,x,643,action,name.title(),lefttop='leftbottom',rightbottom='leftbottom')
toggle(layout,'repeat','repeat_active',400,643,'playlist.isLoop','playlist.setLoop(true)','playlist.setLoop(false)','Repeat playlist',lefttop='leftbottom',rightbottom='leftbottom')
toggle(layout,'shuffle','shuffle_active',444,643,'playlist.isRandom','playlist.setRandom(true)','playlist.setRandom(false)','Shuffle',lefttop='leftbottom',rightbottom='leftbottom')
toggle(layout,'volume','mute',840,643,'vlc.isMute','vlc.mute()','vlc.mute()','Mute / unmute',lefttop='rightbottom',rightbottom='rightbottom')
image(layout,'track',890,665,130,4,resize='scale',lefttop='rightbottom',rightbottom='rightbottom')
ET.SubElement(layout,'Slider',id='volumeSlider',x='890',y='659',points='(0,8),(130,8)',up='knob_up',over='knob_over',down='knob_down',value='volume',tooltiptext='Volume: $V%',lefttop='rightbottom',rightbottom='rightbottom')
label(layout,'$V%',1030,660,50,color=MUTED,alignment='right',lefttop='rightbottom',rightbottom='rightbottom')
label(layout,'$N',16,713,720,'small',MUTED,lefttop='leftbottom',rightbottom='rightbottom')
label(layout,'3.0.24  /  CROP FIX',870,713,208,'small','#647b91',alignment='right',lefttop='rightbottom',rightbottom='rightbottom')
image(layout,'resize',1080,710,20,20,lefttop='rightbottom',rightbottom='rightbottom',action='resizeSE')

im,d=canvas(500,500);d.rectangle(box((0,0,500,500)),fill='#151c27');line(d,[(0,0),(500,0)],'#45546a');save('queuebg',im)
queue=ET.SubElement(theme,'Window',id='queue',visible='false',x='260',y='180')
ql=ET.SubElement(queue,'Layout',id='queueLayout',width='500',height='500')
image(ql,'queuebg',0,0,500,500,action='move')
label(ql,'Playlist',18,18,400,'title')
button(ql,'close',456,5,'queue.hide()','Close playlist')
ET.SubElement(ql,'Playtree',id='queueTree',x='12',y='48',width='476',height='384',font='body',fgcolor=FG,playcolor=CYAN,bgcolor1='#111721',bgcolor2='#151c27',selcolor='#284656',flat='false')
button(ql,'open',12,446,'playlist.add()','Add media')
button(ql,'play',62,446,'vlc.play()','Play selected item')
label(ql,'Double-click a track to play',126,463,340,'small',MUTED)

# Skins2 recognises this window ID and reveals it for fullscreen playback.
im,d=canvas(650,90);rounded(d,(0,0,649,89),'#151c27',10,'#34475a');save('fullbg',im)
full=ET.SubElement(theme,'Window',id='fullscreenController',visible='false',position='South',ymargin='3%')
fl=ET.SubElement(full,'Layout',id='fullLayout',width='650',height='90')
image(fl,'fullbg',0,0,650,90)
image(fl,'track',20,19,610,4,resize='scale')
ET.SubElement(fl,'Slider',x='20',y='13',points='(0,8),(610,8)',up='knob_up',over='knob_over',down='knob_down',value='time')
toggle(fl,'play','pause',18,36,'vlc.isPlaying','vlc.play()','vlc.pause()','Play / pause')
button(fl,'previous',70,36,'playlist.previous()','Previous')
button(fl,'next',114,36,'playlist.next()','Next')
label(fl,'$T / $D',184,54,300,color=FG)
button(fl,'volume',542,36,'vlc.mute()','Mute')
button(fl,'fullscreen',590,36,'vlc.fullscreen()','Exit fullscreen')

# A single atlas keeps startup fast: Skins2 opens and decodes each Bitmap.
atlas_width = 2048
x = y = row_height = 0
placements = {}
for name, im in sorted(sprites.items(), key=lambda item: -item[1].height):
    if x + im.width > atlas_width:
        x = 0
        y += row_height
        row_height = 0
    placements[name] = (x, y)
    x += im.width
    row_height = max(row_height, im.height)
atlas = Image.new('RGBA', (atlas_width, y + row_height), (0,0,0,0))
bitmap = ET.SubElement(theme,'Bitmap',id='atlas',file='atlas.png',alphacolor='#ff00ff')
for name, im in sprites.items():
    x,y = placements[name]
    atlas.paste(im, (x,y))
    ET.SubElement(bitmap,'SubBitmap',id=name,x=str(x),y=str(y),width=str(im.width),height=str(im.height))
for old_file in assets.glob('*.png'):
    old_file.unlink()
atlas.save(assets/'atlas.png')
ET.indent(theme, space='  ')
xml='<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE Theme PUBLIC "-//VideoLAN//DTD VLC Skins V2.0//EN" "skin.dtd">\n'+ET.tostring(theme,encoding='unicode')+'\n'
(assets/'theme.xml').write_text(xml,encoding='utf-8')
# Render an artwork preview without opening VLC or interacting with the desktop.
preview = Image.new('RGBA',(W,H),'#111722')
for control in layout:
    tag = control.tag
    x,y = int(control.get('x','0')),int(control.get('y','0'))
    if tag == 'Image':
        if control.get('visible') == 'not vlc.isStopped': continue
        art = sprites[control.get('image')]
        size = (int(control.get('width',art.width)),int(control.get('height',art.height)))
        preview.alpha_composite(art.resize(size,Image.Resampling.LANCZOS),(x,y))
    elif tag in ['Button','Checkbox']:
        key = control.get('up') if tag=='Button' else control.get('up1')
        if key == 'play_up': key = 'play_over'
        preview.alpha_composite(sprites[key],(x,y))
    elif tag == 'Slider':
        preview.alpha_composite(sprites['knob_up'],(x,y))
    elif tag == 'Text':
        value=control.get('text','').replace('$T','00:00').replace('$D','00:00').replace('$V','100').replace('$N','Ready to play')
        size={'body':12,'small':11,'title':13}[control.get('font','body')]
        pd=ImageDraw.Draw(preview)
        right=control.get('alignment')=='right'
        tx=x+int(control.get('width','0')) if right else x
        pd.text((tx,y),value,font=ImageFont.truetype(str(FONT),size),fill=control.get('color',FG),anchor='rt' if right else 'lt')
preview.convert('RGB').save(out/'aurora-dark-preview.png')
with zipfile.ZipFile(out/'aurora-dark.vlt','w',zipfile.ZIP_DEFLATED) as z:
    for file in sorted(assets.glob('*')):
        if file.suffix in ['.png','.xml']: z.write(file,file.name)
    z.write(FONT,'FreeSans.ttf')

# New desktop artwork keeps VLC's cone as the recognizable app identity.
im,d=canvas(256,256);rounded(d,(4,4,252,252),'#121b2a',52,'#304a63',2)
for offset,alpha in [(0,40),(10,25),(22,15)]:
    d.ellipse(box((38-offset,34-offset,218+offset,214+offset)),fill=(71,182,222,alpha))
polygon(d,[(128,37),(188,195),(68,195)],'#ff974c')
polygon(d,[(108,90),(148,90),(160,120),(96,120)],'#fff4e5')
polygon(d,[(84,153),(172,153),(185,187),(71,187)],'#fff4e5')
rounded(d,(53,192,203,212),'#c56b35',8)
im=im.resize((256,256),Image.Resampling.LANCZOS)
im.save(out/'aurora-dark.ico',sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
print('Created',out/'aurora-dark.vlt')
