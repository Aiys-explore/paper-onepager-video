#!/usr/bin/env python3
import argparse, json, math, re, shutil, subprocess, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H=1440,2036
PAD, COL, RX, MAXY=68,613,759,1891
P,I,M,A,B,G,U,T='#F8F6F0','#233039','#495863','#A13C25','#AAB9BF','#D4D6CE','#EFEEE6','#F1E1D7'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def fc(face):
    return subprocess.check_output(['fc-match','-f','%{file}',face],text=True,stderr=subprocess.DEVNULL)
def diagram_data(b, weighted):
    sides=[]
    for name in ('left','right'):
        rows=b[name]
        require(isinstance(rows,list) and 1<=len(rows)<=4,'Diagram needs 1–4 nodes per side')
        require(all(isinstance(r,list) and len(r)==2 and all(isinstance(s,str) and s.strip() for s in r) for r in rows),'Nodes need [id, label]')
        side=dict(rows)
        require(len(side)==len(rows),'Diagram node IDs must be unique')
        sides.append(side)
    left,right=sides
    require(not left.keys() & right.keys(),'Diagram sides must use distinct node IDs')
    rows=b['links']
    require(isinstance(rows,list) and 1<=len(rows)<=12,'Diagram needs 1–12 links')
    links={}
    for row in rows:
        require(isinstance(row,list) and len(row)==2+weighted,'Invalid diagram link shape')
        l,r,*value=row
        require(isinstance(l,str) and l in left and isinstance(r,str) and r in right,'Diagram link references unknown node')
        require((l,r) not in links,'Diagram links must be unique')
        q=value[0] if weighted else 1
        require(type(q) in (int,float) and math.isfinite(q) and q>0,'Sankey links need positive finite values')
        links[l,r]=q
    require({l for l,r in links}==left.keys() and {r for l,r in links}==right.keys(),'Diagram nodes must have links')
    if weighted:
        require(isinstance(b.get('unit'),str) and b['unit'].strip(),'Sankey requires a common unit')
        require(math.isfinite(sum(links.values())),'Sankey total exceeds numeric range')
    return left,right,links

def curve(x0,y0,x1,y1):
    pts=[]
    for i in range(33):
        t=i/32;u=1-t;mid=(x0+x1)/2
        pts.append((u**3*x0+3*t*u*mid+t**3*x1,u*u*(1+2*t)*y0+t*t*(3-2*t)*y1))
    return pts

def main():
    ap=argparse.ArgumentParser(description='Render a fixed-frame A4 one-pager and a 15-second piano loop')
    ap.add_argument('manifest',type=Path);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--still',action='store_true')
    for k in ('body-font','heading-font','latin-font','number-font','soundfont','audio'):
        ap.add_argument('--'+k,type=Path)
    args=ap.parse_args()
    data=json.loads(args.manifest.read_text(encoding='utf-8'))
    args.out.mkdir(parents=True,exist_ok=True)
    noto=Path('/usr/share/fonts/opentype/noto')
    body=noto/'NotoSerifCJK-Regular.ttc'
    heading=noto/'NotoSerifCJK-Bold.ttc'
    def local(requested,face,fallback):
        if requested:return requested
        candidate=Path(fc(face))
        return candidate if any(q.lower() in candidate.name.lower() for q in ('uming','ukai')) or not fallback.is_file() else fallback
    fonts=[local(args.body_font,'AR PL UMing CN:lang=zh-cn',body),local(args.heading_font,'AR PL UKai CN:lang=zh-cn',heading),args.latin_font or fc('Times New Roman'),args.number_font or fc('Georgia')]
    en=data.get('language','zh')=='en'
    body_size=int(data.get('body_size',28)); leading=float(data.get('line_spacing',1.25))
    require(22<=body_size<=32 and 1.12<=leading<=1.6,'Invalid typography')
    compact=bool(data.get('compact_spacing',False))
    for f in fonts:require(Path(f).is_file(),f'Font missing: {f}')
    @lru_cache(None)
    def font(i,size):return ImageFont.truetype(str(fonts[i]),size,index=2 if Path(fonts[i]).name.startswith('NotoSerifCJK') else 0)
    @lru_cache(None)
    def glyph(i,ch):
        f=font(i,26)
        m=f.getmask(ch); miss=f.getmask(chr(0x10ffff))
        return (m.size,bytes(m))!=(miss.size,bytes(miss))
    pattern=re.compile(r'[+−-]?[0-9]+(?:[.,][0-9]+)*%?|[A-Za-z]+(?:[ ./’_-][A-Za-z]+)*|.')
    @lru_cache(None)
    def shaped(s,n,h):
        raw=[]
        for token in pattern.findall(s):
            i=3 if re.match(r'[+−-]?[0-9]',token) else 2 if token.isascii() else int(h)
            if not all(glyph(i,ch) for ch in token):
                for k in [int(h),0,1,2]:
                    if all(glyph(k,ch) for ch in token): i=k;break
                else:raise ValueError(f'Missing font glyph in {token!r}; supply an appropriate font.')
            if raw and raw[-1][0]==i:raw[-1][1]+=token
            else:raw.append([i,token])
        return [(font(i,n),z) for i,z in raw]
    def width(s,n,h=False):return sum(p.getlength(z) for p,z in shaped(s,n,h))
    break_token=re.compile(r'[（《【“]?(?:[+−-]?\d+(?:[.,]\d+)*(?:[/–→-]\d+(?:[.,]\d+)*)*[A-Za-z%+]*|[A-Za-z]+[A-Za-z0-9]*(?:[-/][A-Za-z0-9]+)*|.)[，。、；：）》】！？”]*')
    def lines(s,n,m,h=False):
        ans=[]
        for row in str(s).splitlines():
            line=''
            # Fall back to character wrapping for unusually long URL/Latin spans.
            units=[]
            for z in break_token.findall(row):
                units.extend(list(z) if width(z,n,h)>m else [z])
            for z in units:
                q=line+z
                if line and width(q,n,h)>m:
                    if z in '，。、；：）》】！？”' and len(line)>2:
                        ans.append(line[:-1].rstrip());line=line[-1]+z
                    else:
                        ans.append(line.rstrip());line=z.lstrip()
                else:line=q
            if line:ans.append(line.rstrip())
        return ans
    base=Image.new('RGB',(W,H),P);d=ImageDraw.Draw(base)
    def tx(x,y,s,n=26,c=I,h=False,al='l'):
        s=str(s);w=width(s,n,h)
        if al=='r':x-=w
        if al=='c':x-=w/2
        require(x>=PAD-4 and x+w<=W-PAD+4 and 0<=y<H-n,f'Text outside page: {s!r}')
        for f,z in shaped(s,n,h):
            d.text((x,y+n),z,font=f,fill=c,anchor='ls');x+=f.getlength(z)
    prose_sources=[data['abstract']]+[b['text'] for col in data['columns'] for sec in col for b in sec['blocks'] if b['type']=='text']
    specs=data.get('text_highlights',[])
    require(isinstance(specs,list),'Highlights must be a list')
    unique=set()
    def count_chars(text):return len(re.sub(r'\s','',text))
    count=sum(count_chars(t) for t in prose_sources)
    for spec in specs:
        phrase=spec['phrase'];start,end=spec['at']
        require(isinstance(phrase,str) and phrase.strip() and phrase not in unique,'Use unique non-empty highlight phrases')
        require(sum(t.count(phrase) for t in prose_sources)==1,'Highlight phrase must match once: '+phrase)
        require(0<start<end<14.9 and end-start>=1,'Highlight window must fit within the loop')
        unique.add(phrase)
    require(5*sum(count_chars(k) for k in unique)<=count,'Highlights exceed 20% of abstract and body text')
    marks=[]
    def para(x,y,s,m=COL,n=None,c=I,highlight=False):
        n=body_size if n is None else n
        a=lines(s,n,m)
        ranges=[(s.index(q['phrase']),s.index(q['phrase'])+len(q['phrase']),q['at']) for q in specs if highlight and q['phrase'] in s]
        cursor=0
        for i,z in enumerate(a):
            yy=y+i*n*leading;tx(x,yy,z,n,c)
            if ranges:
                k=s.find(z,cursor)
                require(k>=0,'Cannot locate wrapped text for highlight')
                cursor=k+len(z)
                for l,r,window in ranges:
                    lo=max(l,k);hi=min(r,cursor)
                    if lo>=hi:continue
                    left=x+width(z[:lo-k],n);piece=z[lo-k:hi-k];ww=width(piece,n)
                    marks.append((left,yy,ww,n,piece,window))
        return y+len(a)*n*leading
    def hr(x,y,w=COL,c=G,n=1):d.line((x,y,x+w,y),fill=c,width=n)
    def box(x,y,w,h,c):d.rectangle((x,y,x+w,y+h),fill=c)
    def label(x,y,s):tx(x,y,s,22,M)
    diagram_motions=[]
    def diagram(b,x,y,weighted):
        left,right,links=diagram_data(b,weighted)
        depth=max(len(left),len(right))
        height=max(104,depth*(53 if weighted else 50))
        x0,x1=x+162,x+COL-162
        if weighted:
            unit=b['unit']; unitlabel=('Unit: ' if en else '单位：')+unit
            require(width(unitlabel,22)<=COL,'Shorten Sankey unit')
            label(x,y,unitlabel);y+=29
            gap=10;total=sum(links.values());scale=(height-gap*(depth-1))/total
            left_start={};right_start={};tags=[]
            for isleft,nodes in ((True,left),(False,right)):
                pos=y+(depth-len(nodes))*gap/2
                for k,(key,name) in enumerate(nodes.items()):
                    pairs=[(key,j) for j in right] if isleft else [(j,key) for j in left]
                    intervals=left_start if isleft else right_start
                    node_h=sum(links.get(pair,0) for pair in pairs)*scale
                    for pair in pairs:
                        if pair in links:
                            h=links[pair]*scale
                            require(h>=2,'Sankey flow too small for this panel; aggregate with evidence or use a table')
                            intervals[pair]=(pos,pos+h);pos+=h
                    val=sum(links.get(pair,0) for pair in pairs)
                    tags.append((isleft,k,name,val,pos-node_h/2,pos-node_h,pos))
                    pos+=gap
            palette=['#D4AD9D','#AFBEC4','#C6C2AB','#ADC4B7']
            for pair in links:
                lt,lb=left_start[pair];rt,rb=right_start[pair]
                top=curve(x0,lt,x1,rt);bottom=curve(x0,lb,x1,rb)
                color=palette[list(left).index(pair[0])]
                d.polygon(top+bottom[::-1],fill=color,outline=M,width=1)
                diagram_motions.append(curve(x0,(lt+lb)/2,x1,(rt+rb)/2))
            for isleft,k,name,val,mid,top,end in tags:
                require(width(name,21)<=131,'Shorten Sankey node label')
                pale=palette[k] if isleft else B
                xx=x0-8 if isleft else x1
                box(xx,top,8,max(1,end-top),pale)
                # Stagger text into evenly readable lanes; use a leader when a small flow crowds a label.
                count=len(left) if isleft else len(right)
                yy=y+(k+.5)*height/count
                edge=xx-7 if isleft else xx+15
                joint=edge-12 if isleft else edge+12
                d.line([(joint,yy),(edge,yy),(xx if isleft else xx+8,mid)],fill=M,width=1)
                anchor=joint-3 if isleft else joint+3
                tx(anchor,yy-22,name,21,I,al='r' if isleft else 'l')
                tx(anchor,yy,f'{val:.5g}',19,A,al='r' if isleft else 'l')
        else:
            ys=[]
            for isleft,nodes in ((True,left),(False,right)):
                centers={}
                for k,(key,name) in enumerate(nodes.items()):
                    cy=y+(k+.5)*height/len(nodes);centers[key]=cy
                    require(width(name,22)<=137,'Shorten relation node label')
                    xleft=x0-150 if isleft else x1
                    box(xleft,cy-19,150,38,U)
                    tx(xleft+75,cy-16,name,22,I,al='c')
                ys.append(centers)
            for l,r in links:
                ey=ys[1][r]
                path=curve(x0,ys[0][l],x1-2,ey)
                d.line(path,fill=M,width=2)
                d.polygon([(x1-1,ey),(x1-9,ey-4),(x1-9,ey+4)],fill=M)
                diagram_motions.append(path)
        return y+height+17
    hr(PAD,54,W-2*PAD,I,3)
    tx(PAD,69,data.get('kicker','Research brief' if en else '研究图解'),25,M);tx(W-PAD,70,data.get('edition',''),22,M,al='r')
    title=data['title'];size=75
    while width(title,size,True)>W-2*PAD and size>46:size-=1
    require(width(title,size,True)<=W-2*PAD,'Shorten title')
    tx(PAD,112,title,size,I,True)
    sy=para(PAD,204,data['subtitle'],W-2*PAD,30,M)
    hr(PAD,sy+15,W-2*PAD)
    sy+=35
    tx(PAD,sy,'Abstract' if en else '摘要',26 if en else 32,I,True)
    sy=para(PAD+112,sy,data['abstract'],W-2*PAD-112,max(26,body_size),highlight=True)
    sy+=12
    sy=para(PAD,sy,('Keywords: ' if en else '关键词：')+data['keywords'],W-2*PAD,21,M)+13
    require(sy<=560,'Masthead too tall: trim abstract or subtitle')
    hr(PAD,sy,W-2*PAD,I,2)
    first=sy+24;d.line((720,first,720,MAXY),fill=G)
    motions=[('line',PAD,244,min(550,width(data['subtitle'],30)),.17)]
    ends=[]
    require(isinstance(data['columns'],list) and len(data['columns'])==2,'Exactly two columns required')
    for x,sections in zip((PAD,RX),data['columns']):
        y=first
        for j,s in enumerate(sections):
            hr(x,y,c=I)
            tx(x,y+10,s['id'],24,A)
            heading=x+max(52,width(str(s['id']),24)+17)
            require(width(s['title'],37,True)<=x+COL-heading,'Shorten section heading')
            tx(heading,y+2,s['title'],37,I,True)
            motions.append(('line',heading,y+48,width(s['title'],37,True),.28+.09*j))
            y+=54 if compact else 61
            for b in s['blocks']:
                kind=b['type']
                if kind=='text':
                    y=para(x,y,b['text'],highlight=True)+(10 if compact else 14)
                    continue
                label(x,y,b['caption']);y+=32 if compact else 37
                if kind=='table':
                    for k,(tag,value) in enumerate(b['rows']):
                        require(width(str(tag),26)<145,'Shorten table label')
                        lh=max(49,len(lines(str(value),24,COL-178))*31+12)
                        if k%2==0:box(x,y,COL,lh,U)
                        tx(x+10,y+7,tag,26,A)
                        para(x+157,y+7,str(value),COL-178,24)
                        y+=lh
                    y+=18
                elif kind=='flow':
                    steps=b['steps'];require(2<=len(steps)<=5,'Flow needs 2–5 steps')
                    step=COL/len(steps)
                    for k,t in enumerate(steps):
                        xx=x+k*step
                        require(width(t,25,True)<step-20,'Shorten flow label')
                        box(xx,y,step-14,50,T if k==len(steps)-1 else U)
                        tx(xx+(step-14)/2,y+8,t,25,I,True,'c')
                        if k<len(steps)-1:tx(xx+step-7,y+9,'→',20,A,False,'c')
                    motions.append(('trace',x+12,y+58,COL-38,.50));y+=83
                elif kind=='bars':
                    require(len(b['series'])==2 and b['max']>0,'Invalid bar legend or maximum')
                    for k,t in enumerate(b['series']):
                        xx=x+k*226;box(xx,y+9,17,13,[A,B][k]);label(xx+26,y,t)
                    y+=40
                    for k,(tag,a,bv) in enumerate(b['rows']):
                        require(0<=a<=b['max'] and 0<=bv<=b['max'],'Bars must fit stated axis')
                        require(width(tag,22)<=143,'Shorten bar label')
                        tx(x,y+8,tag,22)
                        for g in range(5):
                            xx=x+153+g*88;d.line((xx,y,xx,y+44),fill=G)
                        aw,bw=352*a/b['max'],352*bv/b['max']
                        if aw:box(x+153,y+5,aw,12,A)
                        if bw:box(x+153,y+26,bw,14,B)
                        motions.append(('bars',x+153,y,aw,bw,.34+.09*k))
                        for val,offset,color in ((a,0,A),(bv,22,M)):
                            value=f'{val:g}'
                            require(width(value,22)<=100,'Shorten the bar value or normalize with a stated baseline')
                            tx(x+COL,y+offset,value,22,color,al='r')
                        y+=58
                    y+=13
                elif kind=='mini_bars':
                    rows=b['rows'];maximum=b['max']
                    require(isinstance(maximum,(int,float)) and math.isfinite(maximum) and maximum>0 and 2<=len(rows)<=5,'Mini chart needs 2–5 rows and a positive finite maximum')
                    step=COL/len(rows); baseline=y+115; gh=104
                    for fraction in (0,.5,1):
                        yy=baseline-gh*fraction
                        d.line((x,yy,x+COL,yy),fill=G if fraction else M,width=1)
                    for j,(tag,val) in enumerate(rows):
                        require(isinstance(val,(int,float)) and math.isfinite(val) and 0<=val<=maximum,'Mini chart datum outside scale')
                        cx=x+(j+.5)*step;h=gh*val/maximum;bw=min(74,step*.59)
                        require(width(str(tag),22)<step-8,'Shorten mini bar label')
                        if h:
                            box(cx-bw/2,baseline-h,bw,h,A if j==len(rows)-1 else B)
                            diagram_motions.append([(cx-bw*.38,baseline-h+3),(cx+bw*.38,baseline-h+3)])
                        tx(cx,max(y-9,baseline-h-27),str(val),22,I,al='c')
                        tx(cx,baseline+7,tag,22,M,al='c')
                    y=baseline+43
                elif kind in ('relation_graph','sankey'):
                    require(width(b['caption'],22)<=COL,'Shorten diagram caption')
                    y=diagram(b,x,y,kind=='sankey')
                else:raise ValueError(f'Unknown block: {kind}')
                require(y<=MAXY,f'Column overflow after {s["title"]}; cut content')
            y+=9 if compact else 15
        require(y<=MAXY,f'Column overflow by {y-MAXY}px; cut content')
        ends.append(y)
    hr(PAD,1910,W-2*PAD,I,2)
    ry=para(PAD,1923,data['reference'],1030,19,M)
    require(ry<=2005,'Source line too long')
    if data.get('logo'):
        lp=args.manifest.parent/data['logo'];logo=Image.open(lp).convert('RGBA')
        logo=logo.crop(logo.getbbox());logo.thumbnail((38,38),Image.Resampling.LANCZOS)
        base.paste(logo,(W-PAD-logo.width,1922),logo)
    tx(W-PAD,1965,data['credit'],23,M,al='r')
    def ease(q):
        q=min(1,max(0,q));return q*q*(3-2*q)
    def frame(t,show_highlights=True):
        im=base.copy();p=ImageDraw.Draw(im);reset=1-ease((t-14.4)/.52)
        for kind,x,y,w,*tail in motions:
            if kind=='bars':
                z,start=tail;q=(ease((t-start)/1.12)-ease((t-start-1.25)/.4))*reset
                if q>0:
                    if w:p.line((x,y+11,x+w*q,y+11),fill=T,width=2)
                    if z:p.line((x,y+33,x+z*q,y+33),fill=I,width=2)
            else:
                start=tail[0];q=ease((t-start)/1.05)*reset
                if q:
                    p.line((x,y,x+w*q,y),fill=A,width=3)
                    if kind=='trace' and q<.99:
                        xx=x+w*q;p.ellipse((xx-5,y-5,xx+5,y+5),fill=A)
        q=(ease((t-.35)/1.12)-ease((t-1.65)/.45))*reset
        if q>0:
            for pts in diagram_motions:
                end=1+round(q*(len(pts)-1))
                if end>1:p.line(pts[:end],fill=A,width=2)
        if show_highlights:
            for x,y,w,n,phrase,(start,end) in marks:
                if not start<t<end:continue
                a=math.sin(math.pi*(t-start)/(end-start))**2
                if a<.008:continue
                bounds=(int(x),max(0,int(y)),min(W,math.ceil(x+w)),min(H,math.ceil(y+n+5)))
                ink=(35,48,57); warm=(132,53,26)
                bg=(248,246,240); pale=(253,220,150)
                def lerp(rgb,other,q):return tuple(round(u+(v-u)*q) for u,v in zip(rgb,other))
                temp=Image.new('RGB',(bounds[2]-bounds[0],bounds[3]-bounds[1]),lerp(bg,pale,a*.78))
                md=ImageDraw.Draw(temp);xx=x-bounds[0]
                for f,z in shaped(phrase,n,False):
                    md.text((xx,y+n-bounds[1]),z,font=f,fill=lerp(ink,warm,a),anchor='ls')
                    xx+=f.getlength(z)
                im.paste(temp,bounds[:2])
        return im
    frame(3,False).save(args.out/'onepager.png')
    if args.still:return
    require(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg and ffprobe are required')
    wav=args.audio or args.out/'piano-loop.wav'
    if not args.audio:
        from piano import render_piano
        sf=args.soundfont or Path('/usr/share/sounds/sf2/TimGM6mb.sf2')
        require(sf.is_file(),'Supply --soundfont or a looped --audio track')
        render_piano(wav,sf)
    import numpy as np
    stereo=subprocess.check_output(['ffmpeg','-v','error','-i',str(wav),'-map','0:a:0','-ac','2','-ar','48000','-f','f32le','pipe:'])
    a=np.frombuffer(stereo,np.float32).reshape(-1,2)
    require(len(a)==720000,'Audio must decode to exactly 15 seconds at 48kHz')
    require(np.max(np.abs(a))>.01,'Audio is inaudible')
    require(np.max(np.abs(a[-1]-a[0]))<.05,'Audio loop has a large sample discontinuity')
    require(frame(0).tobytes()==frame(359/24).tobytes(),'Opening and closing motion states differ')
    out=args.out/'onepager.mp4'
    proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate','24','-i','pipe:','-i',str(wav),'-frames:v','360','-t','15','-c:v','libx264','-threads','4','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    for i in range(360):proc.stdin.write(frame(i/24).tobytes())
    proc.stdin.close()
    require(proc.wait()==0,'FFmpeg failed')
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))['streams']
    v,a=[next(s for s in info if s['codec_type']==k) for k in ('video','audio')]
    require((v['width'],v['height'],int(v['nb_frames']))==(W,H,360) and all(abs(float(s['duration'])-15)<.03 for s in (v,a)),'Unexpected output timing or geometry')
    subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True)
if __name__=='__main__':main()
