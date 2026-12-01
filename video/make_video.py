"""WTC Final Predictor explainer: PIL frames + local Kokoro voice + MoviePy.
Usage:  python make_video.py stills   -> PNG stills per scene (free visual check)
        python make_video.py          -> render wtc-final-predictor-explainer.mp4
"""
import os, sys, math, hashlib, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
CACHE = os.path.join(HERE, "cache"); os.makedirs(CACHE, exist_ok=True)
STILLS = os.path.join(HERE, "stills"); os.makedirs(STILLS, exist_ok=True)
OUT = os.path.join(HERE, "wtc-final-predictor-explainer.mp4")
MODEL = r"C:\Users\User\.cache\hyperframes\tts\models\kokoro-v1.0.onnx"
VOICES = r"C:\Users\User\.cache\hyperframes\tts\voices\voices-v1.0.bin"
BGM = r"D:\Explainer Videos\claude-code-navigation\assets\bgm\track_loop137.mp3"
VOICE, SPEED = "bf_emma", 0.95
W, H, FPS = 1280, 720, 24
SR = 24000
GAP, TAIL = 0.55, 0.9

BG = (11, 18, 32); CARD = (24, 34, 58); LINE = (45, 62, 98)
TX = (240, 244, 250); MUT = (160, 174, 198); GOLD = (251, 191, 36); ACC = (76, 201, 240); GREEN = (52, 211, 153); RED = (248, 113, 113)
FB = r"C:\Windows\Fonts\segoeuib.ttf"; FR = r"C:\Windows\Fonts\segoeui.ttf"
_f = {}
def font(sz, bold=True):
    k = (sz, bold)
    if k not in _f: _f[k] = ImageFont.truetype(FB if bold else FR, sz)
    return _f[k]

def mix(c, a, bg=BG):
    a = max(0.0, min(1.0, a)); return tuple(int(bg[i] + (c[i] - bg[i]) * a) for i in range(3))
def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

TEAMS = [("SA", (18,128,92), (255,255,255)), ("AUS", (242,183,5), (34,34,34)), ("NZ", (43,47,58), (255,255,255)),
         ("IND", (30,102,208), (255,255,255)), ("ENG", (200,16,46), (255,255,255)), ("BAN", (10,125,90), (255,255,255)),
         ("WI", (123,15,43), (255,255,255)), ("SL", (42,79,176), (255,255,255)), ("PAK", (11,107,47), (255,255,255))]

def ctext(d, xy, s, f, fill, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)
def pill(d, box, fill, text=None, tf=None, tfill=None, r=None):
    d.rounded_rectangle(box, radius=r or (box[3]-box[1])//2, fill=fill)
    if text: d.text(((box[0]+box[2])/2, (box[1]+box[3])/2), text, font=tf, fill=tfill, anchor="mm")
def badge(d, cx, cy, r, code, col, tc, a=1.0):
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=mix(col, a), outline=mix((255,255,255), a*0.3))
    d.text((cx, cy), code, font=font(int(r*0.62)), fill=mix(tc, a), anchor="mm")

# ---------- scenes ----------
class Scene:
    def __init__(s, tag, sents, kind, lead=0.0, **kw):
        s.tag, s.sents, s.kind, s.lead = tag, sents, kind, lead; s.__dict__.update(kw)

SERIES_CHIPS = [("AUS v NZ", 4), ("SA v ENG", 3), ("IND v AUS", 5), ("NZ v SL", 2), ("BAN v ENG", 2), ("SL v SA", 2), ("PAK v NZ", 2)]
def row(i): return [80, 192 + 61*(i-1), 900, 246 + 61*(i-1)]

SCENES = [
 Scene("", ["Only two teams will play the World Test Championship final at The Oval next June.",
            "Nine nations are fighting for those two places, and every Test result changes the maths."], "title", lead=2.0),
 Scene("HOW IT WORKS", ["The rule is simple.",
            "A Test win is worth twelve points, and a draw is worth four.",
            "A team's percentage is the points it has won, divided by the points it could have won.",
            "When the cycle ends, the two highest percentages go to the final."], "rule"),
 Scene("THE PROBLEM", ["The hard part is what happens next.",
            "Seven series are still to be played.",
            "Together, they can finish in more than four million different ways.",
            "Nobody can work that out by hand."], "problem"),
 Scene("THE APP", ["So this app counts every one of them.",
            "Each remaining Test gets a win, draw or loss chance, based on team strength and home advantage.",
            "The answer is one number for each nation: its chance of reaching the final.",
            "Right now, South Africa lead at ninety-eight percent, Australia are at sixty-nine, New Zealand twenty-seven, and India just seven.",
            "Bangladesh, West Indies, Sri Lanka and Pakistan can no longer get there."], "shot",
       img="base_ind.png", cams=[(0,(60,100,860)), (2,(60,100,860))],
       hls=[(2,0.2,[[365,195,810,245],[365,256,810,306],[365,317,810,367],[365,378,810,428],[365,440,810,490]]),
            (3,0.0,[row(1)]), (3,0.2,[row(2)]), (3,0.42,[row(3)]), (3,0.62,[row(4)]),
            (4,0.0,[[80,500,900,740]])],
       cams2=[(4,(60,330,860))]),
 Scene("STEP 1", [], "divider", dur=1.7, big="Pick a team", small="Tap any nation to see what it needs"),
 Scene("A TEAM'S PATH", ["Tap a team, and it tells you what it needs, in plain words.",
            "India must win all five remaining Tests against Australia to have even odds.",
            "Four wins gives them about forty-eight percent. Three wins, only five.",
            "It also shows which other results matter most, like Australia against New Zealand."], "shot",
       img="base_ind.png", cams=[(0,(60,775,860)), (1,(60,955,860)), (3,(60,1000,860))],
       hls=[(1,0.25,[[70,986,640,1024]]), (2,0.0,[[72,1182,910,1240]]), (3,0.2,[[70,1316,910,1408]])]),
 Scene("STEP 2", [], "divider", dur=1.7, big="What if…?", small="Play out any series you like"),
 Scene("WHAT-IF", ["Then try the what-if buttons.",
            "Pick how any series ends, and every chance updates straight away.",
            "Say India beat Australia five nil. India jump to ninety percent, and Australia fall below one.",
            "Now add an Australian win over New Zealand, and India reach ninety-nine percent.",
            "But if New Zealand win that series instead, India drop back to sixty-seven."], "shot",
       imgs=[(0,"base_ind.png"),(2,"ind50.png"),(3,"ind_aus_win.png"),(4,"ind_nz_win.png")],
       cams=[(0,(60,1465,860)), (2,(60,100,860))],
       hls=[(1,0.2,[[70,1722,910,1774]]), (2,0.15,[row(2)]), (2,0.6,[row(4)]), (3,0.2,[row(1)]), (4,0.2,[row(2)])],
       chips=[(2,"INDIA 5–0 AUSTRALIA"),(3,"+ AUS WIN v NZ"),(4,"+ NZ WIN v AUS")]),
 Scene("STEP 3", [], "divider", dur=1.7, big="Ask a question", small="Type it in plain words"),
 Scene("ASK IT", ["You can also just ask a question.",
            "Type it in plain words. For example: can India win all five Tests and still miss the final?",
            "The app checks all four million endings. And the answer is yes. About one time in ten, India win every Test and still miss out.",
            "When that happens, South Africa and New Zealand play the final.",
            "It usually needs New Zealand to win their series against Australia, Pakistan and Sri Lanka."], "shot",
       imgs=[(0,"ask_empty.png"),(2,"ask_ind.png")],
       cams=[(0,(60,130,860)), (2,(60,300,860))],
       hls=[(1,0.1,[[82,222,898,268]]), (2,0.3,[[82,332,898,395]]), (3,0.0,[[82,400,898,458]]), (4,0.0,[[82,470,898,612]])],
       chips=[(1,"ASK IN PLAIN WORDS"),(2,"YES · ABOUT 10%")]),
 Scene("YOUR CALL", ["These are estimates, not forecasts.",
            "The team strengths are my own judgement, so if you rate a team differently, change it and watch the numbers move.",
            "The standings are as of the first of December, twenty twenty-six, and the data is easy to update."], "sliders"),
 Scene("", ["To try it yourself, open the link on screen.",
            "Pick your team, see what it needs, and find out how likely it is to reach The Oval.",
            "Thanks for watching."], "end"),
]

# ---------- narration ----------
_k = None
def tts(text):
    global _k
    h = hashlib.md5((VOICE + str(SPEED) + text).encode()).hexdigest()[:16]
    p = os.path.join(CACHE, h + ".npy")
    if os.path.exists(p): return np.load(p)
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(MODEL, VOICES)
    s, sr = _k.create(text, voice=VOICE, speed=SPEED, lang="en-gb")
    assert sr == SR
    s = np.asarray(s, dtype=np.float32); np.save(p, s); return s

def build_timeline():
    t = 0.0; sc_info = []
    for sc in SCENES:
        start = t; st = []
        if sc.kind == "divider":
            dur = sc.dur
            sc_info.append((sc, start, dur, [], [])); t += dur; continue
        cur = start + sc.lead; auds = []
        for s in sc.sents:
            a = tts(s); st.append(cur); auds.append(a); cur += len(a) / SR + GAP
        dur = (cur - start) + TAIL
        sc_info.append((sc, start, dur, st, auds)); t += dur
    return sc_info, t

# ---------- drawing ----------
FX, FY, FW, FH = 140, 80, 1000, 540
def draw_caption(d, text, a=1.0):
    d.rectangle((0, 640, W, H), fill=mix((6, 10, 20), 1))
    words = text.split(); lines = []; cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font(27, False)) > 1120 and cur: lines.append(cur); cur = w
        else: cur = trial
    lines.append(cur)
    y0 = 675 - (len(lines) - 1) * 18
    for i, l in enumerate(lines): d.text((W/2, y0 + i*36), l, font=font(27, False), fill=mix(TX, a), anchor="mm")

def draw_tag(d, tag):
    if not tag: return
    f = font(22); w = d.textlength(tag, font=f) + 44
    pill(d, (60, 26, 60 + w, 66), GOLD, tag, f, (30, 24, 4))

IMGS = {}
def getimg(n):
    if n not in IMGS: IMGS[n] = Image.open(os.path.join(SHOTS, n)).convert("RGB")
    return IMGS[n]

def lerp(a, b, x): return a + (b - a) * x

def cam_box(cams, ev):
    """cams: list of (sentence_idx, (x,y,w)). ease between keyframes over 0.9s after each keyframe starts."""
    prev = cams[0][1]; box = cams[0][1]
    for i, (si, b) in enumerate(cams):
        t0 = ev(si)
        if t0 < 0: break
        p = ease(t0 / 0.9)
        pb = cams[i-1][1] if i > 0 else b
        box = tuple(lerp(pb[j], b[j], p) for j in range(3))
    return box

def draw_shot(img, d, sc, t_loc, ev):
    name = sc.__dict__.get("img")
    if name is None:
        name = sc.imgs[0][1]
        for si, nm in sc.imgs:
            if ev(si) >= 0: name = nm
    src = getimg(name)
    cams = list(sc.cams)
    box = cam_box(cams, ev) if len(cams) else (60, 100, 860)
    if getattr(sc, "cams2", None):
        box = cam_box(cams + sc.cams2, ev)
    x, y, w = box; h = w * FH / FW
    crop = src.crop((int(x), int(y), int(x + w), int(y + h))).resize((FW, FH), Image.LANCZOS)
    img.paste(crop, (FX, FY))
    sc_ = FW / w
    d.rounded_rectangle((FX-3, FY-3, FX+FW+3, FY+FH+3), radius=6, outline=mix(LINE, 1), width=3)
    # highlights: latest active event
    active = None
    for si, frac, rects in getattr(sc, "hls", []):
        # event time = sentence start + frac * sentence length
        st = ev(si, frac=frac)
        if st >= 0: active = (st, rects)
    if active:
        st, rects = active; a = ease(st / 0.4)
        for r in rects:
            bx = (FX + (r[0]-x)*sc_, FY + (r[1]-y)*sc_, FX + (r[2]-x)*sc_, FY + (r[3]-y)*sc_)
            bx = (max(bx[0], FX+4), max(bx[1], FY+4), min(bx[2], FX+FW-4), min(bx[3], FY+FH-4))
            if bx[2] > bx[0] and bx[3] > bx[1]:
                d.rounded_rectangle(bx, radius=10, outline=mix(GOLD, a), width=4)
    chip = None
    for si, txt in getattr(sc, "chips", []):
        if ev(si) >= 0: chip = (si, txt)
    if chip:
        a = ease(ev(chip[0]) / 0.4); f = font(24)
        wd = d.textlength(chip[1], font=f) + 40
        pill(d, (FX+FW-wd-16, FY+FH-62, FX+FW-16, FY+FH-16), mix(GOLD, a), chip[1], f, mix((30,24,4), a))

def draw_title(d, t, ev, final=False):
    a = ease((t - 0.2) / 1.2)
    pill(d, (W/2-300, 150, W/2+300, 204), mix(GOLD, a), "WORLD TEST CHAMPIONSHIP · 2025–27", font(25), mix((30,24,4), a))
    ctext(d, (W/2, 290), "Who reaches the final?", font(88), mix(TX, a))
    ctext(d, (W/2, 372), "A predictor for every Test nation", font(34, False), mix(ACC, a))
    for i, (c, col, tc) in enumerate(TEAMS):
        aa = ease((t - 0.8 - i * 0.08) / 0.5)
        badge(d, W/2 - 4*88 + i*88, 470, 32, c, col, tc, aa)

def draw_rule(d, t, ev):
    a0 = ease(ev(0) / 0.6)
    ctext(d, (W/2, 120), "How does a team earn a place?", font(46), mix(TX, a0))
    for i, (lab, pts, col) in enumerate([("WIN", "12", GREEN), ("TIE", "6", ACC), ("DRAW", "4", GOLD)]):
        aa = ease((ev(1) - 0.15 * i) / 0.6)
        x0 = 140 + i * 350
        d.rounded_rectangle((x0, 180, x0 + 300, 340), radius=18, fill=mix(CARD, aa), outline=mix(col, aa), width=3)
        ctext(d, (x0 + 150, 220), lab, font(28), mix(col, aa)); ctext(d, (x0 + 150, 285), pts + " pts", font(62), mix(TX, aa))
    a2 = ease(ev(2) / 0.7)
    d.rounded_rectangle((140, 370, 1140, 480), radius=18, fill=mix(CARD, a2), outline=mix(LINE, a2), width=2)
    ctext(d, (W/2, 412), "PCT  =  points won  ÷  points available", font(38), mix(TX, a2))
    ctext(d, (W/2, 454), "Win every Test and you sit on 100%", font(23, False), mix(MUT, a2))
    a3 = ease(ev(3) / 0.7)
    d.rounded_rectangle((140, 515, 1140, 600), radius=42, fill=mix(GOLD, a3))
    ctext(d, (W/2, 557), "Top two PCT  →  the FINAL  ·  The Oval, 8–12 June 2027", font(31), mix((30,24,4), a3))

def draw_problem(d, t, ev):
    a0 = ease(ev(0) / 0.6)
    ctext(d, (W/2, 120), "What happens next?", font(52), mix(TX, a0))
    for i, (lab, n) in enumerate(SERIES_CHIPS):
        aa = ease((ev(1) - 0.12 * i) / 0.5)
        col, row_ = i % 4, i // 4
        x0 = 140 + col * 255 + (row_ * 128 if row_ else 0); y0 = 185 + row_ * 105
        d.rounded_rectangle((x0, y0, x0 + 235, y0 + 90), radius=16, fill=mix(CARD, aa), outline=mix(LINE, aa), width=2)
        ctext(d, (x0 + 117, y0 + 34), lab, font(28), mix(TX, aa)); ctext(d, (x0 + 117, y0 + 66), f"{n} Tests", font(22, False), mix(MUT, aa))
    a2 = ease(ev(2) / 0.6)
    p = ease(ev(2) / 2.8)
    ctext(d, (W/2, 445), f"{int(4082400 * p):,}", font(112), mix(GOLD, a2))
    ctext(d, (W/2, 525), "possible combinations of results", font(32, False), mix(MUT, a2))
    a3 = ease(ev(3) / 0.6)
    ctext(d, (W/2, 585), "Every one of them changes who reaches the final", font(30), mix(TX, a3))

def draw_divider(d, sc, t):
    a = ease(t / 0.5) * (1 - ease((t - (sc.dur - 0.5)) / 0.5))
    ctext(d, (W/2, 320), sc.big, font(96), mix(TX, a)); ctext(d, (W/2, 410), sc.small, font(32, False), mix(ACC, a))
    d.rounded_rectangle((W/2-60, 460, W/2+60, 466), radius=3, fill=mix(GOLD, a))

def draw_sliders(d, t, ev):
    items = [("Team strength", 0.62, GREEN), ("Draw chance", 0.35, ACC), ("Home advantage", 0.48, GOLD)]
    for i, (lab, base, col) in enumerate(items):
        aa = ease((ev(0) - 0.25 * i) / 0.6)
        y = 215 + i * 110
        ctext(d, (150, y), lab, font(34), mix(TX, aa), anchor="lm")
        d.rounded_rectangle((520, y-8, 1100, y+8), radius=8, fill=mix(LINE, aa))
        k = base + 0.12 * math.sin(max(ev(0), 0) * 1.1 + i * 1.7)
        kx = 520 + 580 * k
        d.rounded_rectangle((520, y-8, kx, y+8), radius=8, fill=mix(col, aa))
        d.ellipse((kx-18, y-18, kx+18, y+18), fill=mix((255,255,255), aa), outline=mix(col, aa), width=4)
    a0 = ease(ev(0) / 0.6)
    ctext(d, (W/2, 120), "Estimates, not forecasts", font(52), mix(TX, a0))
    a2 = ease(ev(2) / 0.6)
    ctext(d, (W/2, 560), "Data: Wikipedia, as of 1 December 2026", font(28, False), mix(MUT, a2))

def draw_end(d, t, ev):
    a0 = ease(ev(0) / 0.7)
    ctext(d, (W/2, 190), "WTC 2025–27", font(60), mix(GOLD, a0)); ctext(d, (W/2, 270), "Final Predictor", font(90), mix(TX, a0))
    a1 = ease(ev(0) / 0.9)
    pill(d, (W/2-430, 340, W/2+430, 420), mix(ACC, a1), "ghadgech.github.io/wtc-final-predictor", font(44), mix((4, 32, 43), a1))
    for i, (c, col, tc) in enumerate(TEAMS):
        badge(d, W/2 - 4*88 + i*88, 520, 30, c, col, tc, ease(ev(1) / 0.7))
    a2 = ease(ev(2) / 0.7)
    ctext(d, (W/2, 600), "Thanks for watching", font(34, False), mix(MUT, a2))

SC_INFO, TOTAL = build_timeline()
def frame_at(t):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    cur = SC_INFO[-1]
    for si in SC_INFO:
        if si[1] <= t < si[1] + si[2]: cur = si; break
    sc, start, dur, st, auds = cur
    tl = t - start
    lens = [len(a) / SR for a in auds]
    def ev(i, frac=0.0):
        if i >= len(st): return -1
        s = st[i] + frac * lens[i]
        return (t - s) if t >= s else -1
    if sc.kind == "divider":
        draw_divider(d, sc, tl); return img
    draw_tag(d, sc.tag)
    if sc.kind == "title": draw_title(d, tl, ev)
    elif sc.kind == "rule": draw_rule(d, tl, ev)
    elif sc.kind == "problem": draw_problem(d, tl, ev)
    elif sc.kind == "shot": draw_shot(img, d, sc, tl, ev)
    elif sc.kind == "sliders": draw_sliders(d, tl, ev)
    elif sc.kind == "end": draw_end(d, tl, ev)
    # caption: current sentence
    txt = None
    for i in range(len(st)):
        if t >= st[i] - 0.05 and t < st[i] + lens[i] + GAP: txt = sc.sents[i]
    if txt: draw_caption(d, txt)
    return img

def build_audio():
    n = int(TOTAL * SR) + SR
    nar = np.zeros(n, dtype=np.float32)
    for sc, start, dur, st, auds in SC_INFO:
        for s, a in zip(st, auds):
            i = int(s * SR); nar[i:i+len(a)] += a
    nar *= 0.9 / max(1e-6, np.abs(nar).max())
    bgm_wav = os.path.join(CACHE, "bgm.wav")
    if not os.path.exists(bgm_wav):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", BGM, "-ac", "1", "-ar", str(SR), bgm_wav], check=True)
    with wave.open(bgm_wav) as w:
        b = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    reps = int(math.ceil(n / len(b))); b = np.tile(b, reps)[:n] * 0.13
    fade = SR * 2; b[:fade] *= np.linspace(0, 1, fade); b[-fade:] *= np.linspace(1, 0, fade)
    mix_ = np.clip(nar + b, -1, 1)
    p = os.path.join(CACHE, "mix.wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix_ * 32767).astype(np.int16).tobytes())
    return p

if __name__ == "__main__":
    print("total", round(TOTAL, 1), "s")
    for sc, start, dur, st, auds in SC_INFO: print(f"  {start:6.1f}s  {dur:5.1f}s  {sc.tag or sc.kind}")
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for k, (sc, start, dur, st, auds) in enumerate(SC_INFO):
            pts = [start + 1.0] if sc.kind == "divider" else [s + 1.6 for s in st]
            for j, tt in enumerate(pts): frame_at(min(tt, start + dur - 0.1)).save(os.path.join(STILLS, f"s{k:02d}_{j}.png"))
        print("stills saved"); sys.exit()
    from moviepy import VideoClip, AudioFileClip
    wav = build_audio()
    clip = VideoClip(lambda t: np.array(frame_at(t)), duration=TOTAL).with_fps(FPS)
    clip = clip.with_audio(AudioFileClip(wav).subclipped(0, TOTAL - 0.05))
    clip.write_videofile(OUT, fps=FPS, codec="libx264", audio_codec="aac", preset="medium", bitrate="2500k", logger="bar")
    print("done", OUT)
