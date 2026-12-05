from common import *
from urllib.parse import urlsplit
TOOLS={
"probe":("Media information","Inspect streams, codec and duration with ffprobe.",[("input","Media file","","file")]),
"convert":("Convert video","Encode local video to MP4 / H.264 + AAC.",[("input","Input video","","file"),("output","New .mp4 file","","save")]),
"compress":("Compress video","Set H.264 CRF (18–35); higher is smaller.",[("input","Input video","","file"),("output","New .mp4 file","","save"),("crf","CRF","28","text")]),
"audio":("Extract audio","Convert local media to MP3.",[("input","Input media","","file"),("output","New .mp3 file","","save")]),
"trim":("Trim video","Extract a clip, re-encoding for accurate boundaries.",[("input","Input video","","file"),("output","New .mp4 file","","save"),("start","Start seconds","0","text"),("duration","Duration seconds","10","text")]),
"thumbnail":("Thumbnail","Extract one frame to PNG.",[("input","Input video","","file"),("output","New .png file","","save"),("start","Seconds","1","text")]),
"transcribe":("Transcribe / translate","Local Whisper CLI; translation is into English only.",[("input","Input media","","file"),("output","New output directory","","text"),("task","transcribe / translate","transcribe","text")]),
"url-info":("Online media metadata","Inspect public, authorized HTTPS media metadata with yt-dlp; no download.",[("url","HTTPS URL","","text")]),
}

def seconds(value,lo=0,hi=86400):
    import math
    n=float(value)
    if not math.isfinite(n) or not lo<=n<=hi:raise ValueError("Seconds out of range")
    return str(n)

def run(tool,o):
    if tool=="url-info":
        u=urlsplit(o["url"])
        if u.scheme!="https" or not u.hostname or u.username or u.password:raise ValueError("Use an authorized HTTPS URL without credentials")
        raw=command(["yt-dlp","--ignore-config","--no-playlist","--skip-download","--dump-single-json","--",o["url"]],60)
        d=json.loads(raw);return {k:d.get(k) for k in ("id","title","duration","extractor","webpage_url","availability")}
    p=source(o["input"])
    if tool=="probe":return json.loads(command(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(p)]))
    out=destination(o["output"])
    if tool=="transcribe":
        task=o.get("task","transcribe")
        if task not in ("transcribe","translate"):raise ValueError("Invalid task")
        out.mkdir();command(["whisper",str(p),"--model","base","--task",task,"--output_dir",str(out),"--output_format","all"],3600);return {"directory":str(out),"files":[x.name for x in out.iterdir()]}
    suffix={"convert":".mp4","compress":".mp4","audio":".mp3","trim":".mp4","thumbnail":".png"}[tool]
    if out.suffix.lower()!=suffix:raise ValueError("Output must end in "+suffix)
    args=["ffmpeg","-nostdin","-n","-v","error"]
    if tool in ("trim","thumbnail"):args += ["-ss",seconds(o.get("start","0"))]
    args += ["-i",str(p)]
    if tool=="audio":args += ["-vn","-c:a","libmp3lame","-q:a","2"]
    elif tool=="thumbnail":args += ["-frames:v","1","-update","1"]
    else:
        crf=int(o.get("crf","23")) if tool=="compress" else 23
        if not 18<=crf<=35:raise ValueError("CRF 18–35")
        if tool=="trim":args += ["-t",seconds(o.get("duration","10"),.001)]
        args += ["-map","0:v:0","-map","0:a:0?","-c:v","libx264","-crf",str(crf),"-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart"]
    command(args+[str(out)],3600);return {"output":str(out),"bytes":out.stat().st_size}
