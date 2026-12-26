#!/usr/bin/env python3
"""Add timed A/B captions or a tagline. Requires Pillow, ffprobe and ffmpeg."""
import argparse, bisect, json, math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from fractions import Fraction
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = {
    "nova": ("Proxima Nova Black.otf",56,76),
    "fredoka": ("FredokaOne-Regular.ttf",55,72),
    "condensed": ("SofiaSansCondensed-Black.ttf",68,89),
    "italic": ("Poppins-BlackItalic.ttf",55,73),
}
COLORS = dict(white="#fffefa",yellow="#ffef13",cyan="#08f6ff",lime="#68ff25")

def font_path(key,override):
    if override:
        if not Path(override).is_file(): raise ValueError("Missing font file")
        return override
    name = FONTS[key][0]
    for base in ("~/Library/Fonts","/Library/Fonts","~/.local/share/fonts","~/.fonts",
                 "/usr/share/fonts/truetype","C:/Windows/Fonts"):
        p=Path(base).expanduser()/name
        if p.is_file(): return str(p)
    if shutil.which("fc-list"):
        for p in subprocess.check_output(["fc-list","-f","%{file}\\n"],text=True).splitlines():
            if Path(p).name.casefold()==name.casefold(): return p
    raise ValueError(f"{name} unavailable. Supply --font-file or select an installed font.")

def probe(path):
    out=subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,duration,avg_frame_rate,r_frame_rate:stream_side_data=rotation:format=duration",
        "-of","json",str(path)])
    meta=json.loads(out)
    if not meta.get("streams"): raise ValueError("No video track")
    v=meta["streams"][0]
    w,h=v["width"],v["height"]
    if any(round(s.get("rotation",0))%180==90 for s in v.get("side_data_list",[])): w,h=h,w
    rate=v["avg_frame_rate"]
    if rate in ("0/0","0/1"):rate=v["r_frame_rate"]
    fps=Fraction(rate).limit_denominator(100000)
    duration=float(v.get("duration") or meta["format"]["duration"])
    if w%2 or h%2 or not (0<fps<=240 and 0<duration<math.inf):
        raise ValueError("Use even dimensions and a valid frame rate and duration")
    return w,h,fps,duration

def layout(w,h,position):
    # Half-open bounds. For 1080x1920, [285,1635) is exactly 1350 rows.
    safe_h=min(h,w*5//4)
    top=(h-safe_h)//2
    bottom=top+safe_h
    scale=min(w/720,safe_h/600)
    band=2*round(80*scale)
    edge=2*round(20*scale)
    if band<32: raise ValueError("Resolution too small")
    y={"top":top+edge,"center":(h-band)//2,"bottom":bottom-edge-band}[position]
    y-=y%2  # Align the overlay to a 4:2:0 chroma sample.
    if not top<=y<=bottom-band: raise ValueError("Invalid safe area")
    return top,bottom,y,band,scale

def read_cues(path):
    data=Path(path).read_text(encoding="utf-8-sig")
    if str(path).lower().endswith(".srt"):
        cues=[]
        for block in re.split(r"\n\s*\n",data.strip()):
            lines=block.splitlines()
            if lines[0].strip().isdigit():lines.pop(0)
            def ms(t):
                h,m,s,f=map(int,re.split("[:,.]",t.strip()))
                return ((h*60+m)*60+s)*1000+f
            a,b=map(ms,lines[0].split("-->"))
            cues.append(dict(text=" ".join(lines[1:]),startMs=a,endMs=b,pageBreakAfter=True))
    else:
        cues=json.loads(data)
        if isinstance(cues,dict):
            if "words" in cues: cues=cues["words"]
            else: cues=[w for seg in cues["segments"] for w in (seg.get("words") or [seg])]
    out=[]
    for cue in cues:
        text=cue.get("text",cue.get("word","")).strip()
        if not text:continue
        if "startMs" in cue:a,b=round(cue["startMs"]),round(cue["endMs"])
        else:a,b=round(cue["start"]*1000),round(cue["end"]*1000)
        if a<0 or b<=a or (out and a<out[-1]["endMs"]):
            raise ValueError(f"Check overlapping or invalid cue at {a} ms")
        parts=text.split()
        if len(parts)>1:
            print(f"Estimating word times for cue at {a} ms",file=sys.stderr)
        weights=[max(2,len(p)) for p in parts]
        total=sum(weights)
        count=0
        for i,(p,weight) in enumerate(zip(parts,weights)):
            start=a+round((b-a)*count/total)
            count+=weight
            end=a+round((b-a)*count/total)
            if end<=start: raise ValueError("Cue too short")
            out.append(dict(text=p,startMs=start,endMs=end,color=cue.get("color"),
                            pageBreakAfter=i==len(parts)-1 and cue.get("pageBreakAfter",False)))
    if not out:raise ValueError("No timed words")
    return out

def group(words,style):
    result=[]
    locked=any(w["pageBreakAfter"] for w in words)
    start=0
    for i,w in enumerate(words):
        final=i==len(words)-1
        gap=0 if final else words[i+1]["startMs"]-w["endMs"]
        limit=i-start+1 >= (4 if style=="A" else 2)
        stop=final or gap>=250 or limit or w["pageBreakAfter"]
        if not locked:
            stop=stop or w["text"].endswith((".",",","!","?","…"))
            if style=="B":stop=stop or w["endMs"]-words[start]["startMs"]>=165
            if style=="A":stop=stop or i-start>=2 or (not final and
                len(" ".join(x["text"] for x in words[start:i+2]))>19)
        if stop:
            result.append(words[start:i+1])
            start=i+1
    return result

@lru_cache(maxsize=12)
def load_font(path,size):
    return ImageFont.truetype(path,size)

class Painter:
    def __init__(self,w,h,style,font,position,override=None):
        self.w,self.h,self.style,self.key=w,h,style,font
        self.top,self.bottom,self.y,self.band,self.scale=layout(w,h,position)
        self.path=font_path(font,override)
        self.blank=Image.new("RGBA",(w,self.band))
        self.base=FONTS[font][1 if style=="A" else 2]

    def paint(self,parts,colors,tag=False):
        w,h,k=self.w,self.band,self.scale
        pop=self.style=="B"
        stroke=round((8 if pop else 5)*2*k)
        maximum=round(self.base*2*k)
        minimum=round((26 if tag else 28)*2*k)
        if len(" ".join(parts))>256:raise ValueError("Shorten the caption")
        for size in range(maximum,minimum-1,-1):
            f=load_font(self.path,size)
            gap=size*.52
            def width(items):
                return sum(f.getlength(p) for p in items)+gap*(len(items)-1)
            rows=[parts]
            if width(parts)>w*1.72 and tag and len(parts)>1:
                cut=min(range(1,len(parts)),key=lambda i:max(width(parts[:i]),width(parts[i:])))
                rows=[parts[:cut],parts[cut:]]
            if max(map(width,rows))>w*1.72:continue
            cap=-f.getbbox("H",anchor="ls")[1]
            pitch=cap+stroke*2+round(5*k)
            if cap+(len(rows)-1)*pitch+stroke*2+40*k>h*2:continue
            layer=Image.new("RGBA",(w*2,h*2))
            draw=ImageDraw.Draw(layer)
            pos=[]
            y=h+cap/2-(len(rows)-1)*pitch/2
            j=0
            for row in rows:
                x=w-width(row)/2
                for word in row:
                    pos.append((x,y,word,colors[j]))
                    x+=f.getlength(word)+gap
                    j+=1
                y+=pitch
            black="#080609"
            for x,y,p,c in pos:
                draw.text((x,y),p,font=f,anchor="ls",fill=black,stroke_width=stroke+1,stroke_fill=black)
            alpha=layer.getchannel("A")
            box=alpha.getbbox()
            if not box: raise ValueError("No visible glyphs")
            if min(box[0],2*w-box[2])<w*.09 or min(box[1],2*h-box[3])<round(k*36): continue
            shadow=Image.new("RGBA",layer.size,(0,0,0,0))
            shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(6*k)).point(lambda v:v*.72))
            shadow.alpha_composite(layer,(0,-round(5*k)))
            draw=ImageDraw.Draw(shadow)
            for x,y,p,c in pos:
                draw.text((x,y-round(5*k)),p,font=f,anchor="ls",fill=c,
                          stroke_width=round(2*k) if pop else 0,stroke_fill=c)
            return shadow.resize((w,h),Image.Resampling.LANCZOS)
        raise ValueError("Text cannot fit. Shorten this line or split the cue: "+" ".join(parts))

    def animate(self,im,age):
        if self.style=="A" or age>=2/30:return im
        factor=.89 if age<1/30 else 1.035
        w,h=round(self.w*factor),round(self.band*factor)
        out=self.blank.copy()
        out.alpha_composite(im.resize((w,h),Image.Resampling.BICUBIC),
                            ((self.w-w)//2,(self.band-h)//2))
        return out

def frames(painter,groups,fps,duration,tag=False):
    first=[g[0]["startMs"] for g in groups]
    if first[0]>=duration*1000:raise ValueError("No caption starts within the video")
    empty=painter.blank.tobytes()
    key=None
    for frame in range(math.ceil(duration*float(fps)-.001)):
        ms=round(frame*1000/fps)
        idx=bisect.bisect_right(first,ms)-1
        if idx<0 or ms>=groups[idx][-1]["endMs"]:
            yield empty
            continue
        page=groups[idx]
        active=bisect.bisect_right([t["startMs"] for t in page],ms)-1
        current=(idx,active if painter.style=="A" else 0)
        if key!=current:
            if tag:
                parts=page[0]["text"].split()
                colors=[COLORS["white"]]*len(parts)
            else:
                parts=[t["text"].upper().rstrip(".,") or t["text"] for t in page]
                if painter.style=="A":
                    colors=[COLORS["yellow" if j==active else "white"] for j in range(len(page))]
                else:
                    default=["cyan","white","yellow","lime"][idx%4]
                    colors=[COLORS[t["color"] or default] for t in page]
            layer=painter.paint(parts,colors,tag)
            stable=layer.tobytes()
            key=current
        age=float(frame/fps)-first[idx]/1000
        if painter.style=="B" and age<2/30-.00051:
            yield painter.animate(layer,age+.00051).tobytes()
        else:yield stable

def render(args):
    w,h,fps,duration=probe(args.video)
    if args.tagline is not None:
        if not args.tagline.strip():raise ValueError("Tagline cannot be empty")
        pages=[[dict(text=args.tagline,startMs=0,endMs=math.ceil(duration*1000))]]
    else:pages=group(read_cues(args.cues),args.style)
    painter=Painter(w,h,args.style,args.font or ("nova" if args.style=="A" else "fredoka"),
                    args.position,args.font_file)
    print(f"{w}x{h} at {fps} fps. Safe rows [{painter.top},{painter.bottom}). "
          f"Caption band [{painter.y},{painter.y+painter.band}).",file=sys.stderr)
    stream=args.output=="-"
    if not stream:
        dst=Path(args.output).resolve()
        if dst.exists() or dst.suffix.lower()!=".mp4": raise ValueError("Choose a new .mp4 output path")
        fd,tmp=tempfile.mkstemp(suffix=".mp4",dir=dst.parent)
        os.close(fd)
    cmd=["ffmpeg","-v","error","-y","-threads","1","-i",str(Path(args.video).resolve()),
         "-f","rawvideo","-pix_fmt","rgba","-s",f"{w}x{painter.band}","-framerate",str(fps),"-i","pipe:0",
         "-filter_complex_threads","1","-filter_complex",
         f"[0:v:0]fps={fps}[base];[base][1:v]overlay=0:{painter.y}:eof_action=pass:repeatlast=0[v]",
         "-map","[v]","-map","0:a:0?","-c:v","libx264","-threads","1","-preset","veryfast",
         "-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",
         "-movflags","+frag_keyframe+empty_moov+default_base_moof" if stream else "+faststart",
         "-f","mp4","pipe:1" if stream else tmp]
    try:
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for data in frames(painter,pages,fps,duration,args.tagline is not None):
                proc.stdin.write(data)
            proc.stdin.close()
            if proc.wait()!=0:raise ValueError("FFmpeg export failed")
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
        if not stream:
            os.link(tmp,dst)
    finally:
        if not stream:Path(tmp).unlink(missing_ok=True)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("video")
    cli.add_argument("output")
    source=cli.add_mutually_exclusive_group(required=True)
    source.add_argument("--cues",help="Word JSON, Whisper JSON or SRT")
    source.add_argument("--tagline",help="Display a fixed line throughout the video")
    cli.add_argument("--style",choices=["A","B"],default="A")
    cli.add_argument("--font",choices=FONTS)
    cli.add_argument("--font-file")
    cli.add_argument("--position",choices=["top","center","bottom"],default="bottom")
    try:render(cli.parse_args())
    except (ValueError,KeyError,IndexError,OSError,subprocess.CalledProcessError) as e:
        cli.exit(1,f"Caption error: {e}\n")
