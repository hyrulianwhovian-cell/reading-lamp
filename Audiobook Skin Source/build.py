"""Builds the skin in ../Audiobook Skin.

  python build.py             rebuild the skin
  python build.py --package   and pack it into Reading Lamp.plexampskin
  python build.py --package --test   the same for Reading Lamp Test, for trying things out
"""
import json,os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
TEST="--test" in sys.argv      # the skin with what's being tried out in it, in a folder of its own (see decorate.py)
NAME="Reading Lamp Test" if TEST else "Reading Lamp"
OUT=os.path.join(os.path.dirname(HERE),"Reading Lamp Test" if TEST else "Audiobook Skin")

def save(path,data):
    """Whole or not at all: Plexamp reads the folder within a second, and OneDrive may hold a file for a moment."""
    import time
    tmp=path+".new"
    with open(tmp,"wb") as f: f.write(data)
    for left in range(20,-1,-1):
        try: os.replace(tmp,path); return
        except PermissionError:
            if not left: raise
            time.sleep(0.5)

# The graphics card makes a drawing ready the first time it's shown, and takes the longer over it the more there is in the file,
# used or not. So every design has a file of its own, made here from the one all of them are drawn in (drawings/, glass/) by leaving
# out the rest. glassN is 0-23 for the ordinary lamps, then the themed ones by their numbers; the others go the same way.
from thin import thin, unread
from small import small
GLASS=[("plain1",[],0,12,0),("plain2",["more"],12,24,12),("themed1",["fit","signs"],24,37,12),("themed2",["fit","more"],37,44,37)]     # designs, extras, first glassN, one past the last, what to take off
def piece(n): return open(os.path.join(HERE,"glass",n+".sksl"),encoding="utf8").read()
def drawing(n): return open(os.path.join(HERE,"drawings",n+".sksl"),encoding="utf8").read()
# The themed lamps take the cover's colours, but for these, which would be lost without one piece of their own: the two hion lines,
# Gatsby's green light, the Emerald City's towers and the jack-o'-lantern.
TELLING={26:"s0 > 0.7",32:"c.g > 0.8 && c.g - c.r > 0.3",40:"c.g > 0.6 && c.g - c.r > 0.24 && c.b > 0.31",43:"s0 > 0.86 || hi0 > 0.99 && c.b < 0.5"}
SHADERS={}      # those made here, by name
for body,more,first,end,off in GLASS:
    code=piece("head").replace("//MORE\n","".join(map(piece,more)))+piece(body)+piece("tail")
    code=code.replace("//RIM"," if (b < 71.0) { b = 7.0 + b * 0.9014; }" if body.startswith("themed") else "")      # no stripes along the rim of a themed one: the picture goes down to it
    for n in range(first,end): SHADERS[f"glass{n}"]=thin(code.replace("TELLING",TELLING.get(n,"false")),{"family":n-off},{})
UNDER={13:6,14:2,15:7,16:2,17:8,18:0}      # the ordinary coat a themed cat has under what it wears
for n in range(13): SHADERS[f"cat{n}"]=thin(drawing("cat"),{"fur":n},{"is":"fur"})
for n in range(13,19): SHADERS[f"cat{n}"]=thin(drawing("cat2"),{"fur":n},{"who":"fur","is":"under"},{"under":UNDER[n]})
for n in range(19): SHADERS[f"mouse{n}"]=thin(drawing("mouse"),{"fur":n},{"who":"fur"})
for n in range(16): SHADERS[f"treat{n}"]=thin(drawing("treat"),{"treat":n},{"got":"treat"})
for n in range(34): SHADERS[f"mark{n}"]=thin(drawing("bookmark"),{"mark":n if n<12 else (n+10 if n<24 else n-12)},{})      # the second dozen are drawn last
for n in range(20): SHADERS[f"moth{n}"]=thin(drawing("moth"),{"kind":n},{})
for n in range(1,8): SHADERS[f"leaf{n}"]=thin(drawing("leaf"),{"leaf":n},{})
for n in ("pages","room","chain","cover","leader","openbook","sign","soft","stars"): SHADERS[n]=drawing(n)
os.makedirs(os.path.join(OUT,"shaders"),exist_ok=True)
for n,code in SHADERS.items(): save(os.path.join(OUT,"shaders",n+".sksl"),small(unread(code)).encode("utf8"))
# The card has one way of drawing a box that lies exactly on the screen's pixels and another for one that doesn't, and makes each ready
# by itself. The big drawings' corners are rounded, far too little to see, which is a third way, but always the same one.
SOFT=0.3
def designs(kind,number,first,end,uniforms,when="",**k):
    """A node for each design from `first` up to `end`, of which the one `number` says is drawn."""
    import re
    got=[]
    for n in range(first,end):
        code=SHADERS[f"{kind}{n}"]; reads=lambda u: re.search(r"^uniform \w+ "+u+";",code,re.M)
        got.append({"type":"shader","shader":f"{kind}{n}","when":f"={number} == {n}.0{when}","uniforms":{u:v for u,v in uniforms.items() if reads(u)},**({"images":{"room":"pictures/room.webp"}} if reads("room") else {}),**k})
    return got

FILL={"position":"absolute","left":0,"right":0,"top":0,"bottom":0}
def st(**k): return k
program='''// A book on a shelf under a reading lamp. The lamp follows the player, the ribbon follows the book.
state float lampOff;                 // the pull chain, kept through restarts
state float listHidden;              // the contents beside the player, put away; kept too
state float bookCount, bookIndex;    // files in this book, and which one is playing (from 0)
state float bookSecs;                // roughly how long the whole book is
state color wallE, accE;
state bool looked;
state color pane1, pane2, pane3, paneC, paneA;     // the glass of the lamp, from the cover
state float settled;                 // seconds since the mouse and its treat were last new to us
out float rehearse;                  // and which of them is being drawn out of sight, to be ready: 1 the mouse, 2 the treat
out float sheetW, sheetH, sheetX, sheetY;                    // which picture of the wallpaper
state float grey, spot;              // the cover is black and white; with a spot of colour on it
state float coverLum;
state float faded;                  // the cover has no more than a tint all over, like an old photograph
state color tone;                    // the colour there is most of on it
state float lot2, lot3, lot4;        // more numbers from the title, 0-996, that the rest is picked by
state bool ready, arriving;
state bool sliding;                  // a finger's on the stars
state float slid, slidStep, slidHold, slidOn;      // the rating it has slid to, the steps counted so far, and how long to show that while the player catches up, and the chapter it's for
out float starsNow;                  // the playing chapter's rating, as it's shown
state float lampTier;                // how big a lamp there is room for
state float who;                     // whose book it is, where that author has designs of their own: a place in AUTHORS, 0 for anybody else
state float albumWas, artistWas, coverWas, leadWas, petsWas, queueWas, placeWas;      // what was playing a moment ago (see main)
state float lampSeed;                // which pattern of glass this book gets
state float swing, swingV;           // the lamp, on its cord (radians)
state float hopY, hopV;              // the book, jumping
state float puff, flick;             // seconds since a landing; a filament catching
state float turnTo, turned, readFor, lastPos, flut;
state float mothT;
state float roam;                    // how long the moth has been at it, or resting
state bool sparing;                  // everything idle holds still: a low battery, or the listener's wish
state float pausedFor;                    // seconds paused
state float tick30, tick15;          // clocks that only move so many times a second, for what drifts and breathes
state float still, stir;             // seconds paused; how long the cat's had to notice the mouse, or forget it
state bool woken;
state float fold;                    // where the open pages lie along the seek bar (0-1)
out float lampX, lampY, lampW, lampH;   // where the lamp hangs
out float turn, perch, mothX, mothY;
out float push, pushT, wayY, wayW, coverTop;       // for a coin: the metal Pushed against and how long since; the middle of its path, and its stretch; and where the cover starts below it
out float catN, mouseN, treatN, cheeseN, metalN, glassN, ownGlass;      // ownGlass: a themed lamp in its signature colours
out color metal, gilt;                // the lamp's castings, and the same metal polished: the chains, the paper, the shelf
out float paperN, shelfN, front;        // which wallpaper and shelf, and how flat the shelf's front is
out float mouseOut, catEyes, catGaze, petTime;

out float shelfBack, markN, edgeN, mothN;       // the shelf's depth; which bookmark, and which page edges
out float light, out01, through, depth;
out color ink, quiet, accent, shade, board, paper, print, printQuiet, starLit, mark4;
out string headline, bookLine;
out bool twoNames, manyParts;
out bool resting;

// Whether option i is in a mix: one bit for each.
bool inMix(float mix1, float i) { return mod(floor(mix1 / floor(pow(2.0, i) + 0.5)), 2.0) > 0.5; }
float hashOf(float x) { x = fract(x * 0.1031 + 0.071); x *= x + 33.33; x *= x + x; return fract(x); }
float3 hsvOf(float3 c) {
    float hi = max(c.r, max(c.g, c.b)); float d = hi - min(c.r, min(c.g, c.b)); float h = 0.0;
    if (d > 0.0001) { if (hi == c.r) { h = (c.g - c.b) / d; } else if (hi == c.g) { h = 2.0 + (c.b - c.r) / d; } else { h = 4.0 + (c.r - c.g) / d; } }
    return float3(fract(h / 6.0 + 1.0), hi > 0.0 ? d / hi : 0.0, hi);
}
float3 rgbOf(float3 k) { float3 q = abs(fract(float3(k.x) + float3(0.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0); return k.z * mix(float3(1.0), clamp(q - 1.0, 0.0, 1.0), k.y); }
float apart(float a, float b) { float d = abs(a - b); return min(d, 1.0 - d); }
float worth(float3 k) { return k.y * sqrt(k.z) * smoothstep(0.10, 0.35, k.z); }
// A point of the cover, i of 25, a little inside its edges.
float3 swatch(float i) {
    float2 uv = float2(0.1 + 0.2 * mod(i, 5.0), 0.1 + 0.2 * floor(i / 5.0)) + (float2(hashOf(i + 1.0), hashOf(i + 60.0)) - 0.5) * 0.13;
    return hsvOf(float4(skin.artArea(uv.x, uv.y, 0.0, 0.0)).rgb);
}
// The book's own pick if it's in the mix, or there isn't one; otherwise the one that r falls on of those that are.
float among(float own, float mix1, float r) {
    if (mix1 < 0.5 || inMix(mix1, own)) { return own; }
    float count = 0.0;
    for (int i = 0; i < 24; i++) { count += inMix(mix1, float(i)) ? 1.0 : 0.0; }
    float left = mod(r, count);
    float got = own;
    for (int i = 0; i < 24; i++) { if (inMix(mix1, float(i))) { if (left > -0.5 && left < 0.5) { got = float(i); } left -= 1.0; } }
    return got;
}
// The lamp metals that go with a warm wall (0), a cool one (1) and a grey one (2).
float suited(float pick, float room) {
    if (room > 1.5) { float g = mod(pick, 6.0); return g < 3.0 ? 3.0 + g : (g < 4.0 ? 8.0 : (g < 5.0 ? 9.0 : 11.0)); }      // pewter, silver, iron, gunmetal, champagne, enamel
    if (room > 0.5) { float c = mod(pick, 8.0); return c < 2.0 ? c : (c < 4.0 ? c + 1.0 : c + 3.0); }                       // bronze, brass, pewter, silver, verdigris, gunmetal, champagne, antique
    float w = mod(pick, 7.0); return w < 3.0 ? w : (w < 4.0 ? 6.0 : w + 5.0);                                                // bronze, brass, copper, rose gold, champagne, antique, enamel
}

// Where the moth is on its way round the lamp, from the middle of its path.
float2 flown(float t, float w) { return float2(max(96.0, w * 0.56) * sin(t) + 16.0 * sin(t * 3.7), 20.0 * sin(t * 1.7 + 1.0) + 7.0 * sin(t * 5.3)); }
// A Coinshot's coin goes otherwise: straight away from whichever piece of metal is Pushed against, a second at a time. These are the
// five metals about the room, and the nine turning points with the metal Pushed next. Each point is in line with that metal and the
// point after, all the way round to the first, so change none of them alone.
float2 metal(float j) { if (j < 0.5) { return float2(-215.0, 165.0); } if (j < 1.5) { return float2(205.0, 185.0); } if (j < 2.5) { return float2(-240.0, -70.0); } if (j < 3.5) { return float2(235.0, -95.0); } return float2(15.0, -230.0); }
float3 shoved(float n) { if (n < 0.5) { return float3(10.8, -34.6, 3.0); } if (n < 1.5) { return float3(-99.1, -4.9, 2.0); } if (n < 2.5) { return float3(-42.2, 21.3, 0.0); } if (n < 3.5) { return float3(17.8, -28.5, 4.0); } if (n < 4.5) { return float3(18.9, 48.2, 0.0); } if (n < 5.5) { return float3(94.2, 10.5, 1.0); } if (n < 6.5) { return float3(62.1, -40.0, 3.0); } if (n < 7.5) { return float3(-39.8, -7.7, 2.0); } return float3(62.9, 24.3, 1.0); }
void main() {
    // What's new. Plexamp 5.0 can miss a book that comes back after nothing's been playing (skin.changed says no), so the skin
    // keeps track of what matters most itself. One more than each, so that 0 is nothing yet.
    float albumIs = track.album.hash() + float(track.album.length) + 1.0; bool newBook = albumIs != albumWas; albumWas = albumIs;
    float artistIs = track.artist.hash() + float(track.artist.length) + 1.0; bool newAuthor = artistIs != artistWas; artistWas = artistIs;
    float coverIs = float(artId) + 1.0; bool newArt = coverIs != coverWas; coverWas = coverIs;
    // 1. The book: the run of queue entries round this one from the same album. Plexamp loads the queue in a window
    //    round the playing track, so a run that reaches the window's edge is taken to go on to the queue's.
    float queueIs = float(queueVersion) + 1.0; float placeIs = float(queuePosition) + 1.0; bool moved = queueIs != queueWas || placeIs != placeWas; queueWas = queueIs; placeWas = placeIs;
    if (moved || newBook || bookCount < 1.0) {
        int q = max(queuePosition - 1, 0);
        float id = queue[q].albumId;
        int back = 0;
        int ahead = 0;
        for (int i = 1; i < 1500; i++) { if (i > queueLoadedBehind || queue[q - i].albumId != id) break; back = i; }
        for (int i = 1; i < 1500; i++) { if (i > queueLoadedAhead || queue[q + i].albumId != id) break; ahead = i; }
        if (back == queueLoadedBehind) { back = q; }
        if (ahead == queueLoadedAhead) { ahead = max(queueLength - queuePosition, 0); }
        bookIndex = float(back);
        bookCount = float(back + ahead + 1);
    }
    manyParts = bookCount > 1.5;
    through = clamp((bookIndex + progress) / bookCount, 0.0, 1.0);

    // 2. A longer book is a thicker one: guessed once a book, so it doesn't swell from chapter to chapter.
    if (newBook || skin.changed(bookCount)) { bookSecs = 0.0; }
    if (bookSecs < 1.0) { bookSecs = duration * bookCount; }
    float thick = 7.0 + 55.0 * pow(clamp(bookSecs / 162000.0, 0.0, 1.0), 0.75);      // an hour or two is a slip of a thing, 45 a doorstop
    float big = clamp(bookH / 330.0, 0.55, 1.15);
    depth = skin.ease(thick * big, 5.0);
    shelfBack = floor(62.0 * big * 0.36 - 2.0);        // room for the thickest

    // 3. What to call it. Many files are named after the book with a number on; then the book's name says it better.
    string t = track.title.lower();
    string a = track.album.lower();
    bool sameName = a.length > 0 && (t.contains(a) || !manyParts);
    headline = sameName ? track.album : track.title;
    bookLine = track.album;
    twoNames = !sameName && a.length > 0;

    if (newBook || newAuthor || lampSeed == 0.0) {
        string by = track.artist.lower(); who = 0.0;
FIND_author
        // Four numbers from 0 to 996: two from the name in small letters, two from it in capitals.
        float h = track.album.lower().hash() * 997.0;
        float g = track.album.upper().hash() * 997.0;
        lampSeed = floor(h) / 997.0;
        lot2 = floor(fract(h) * 997.0);
        lot3 = floor(g);
        lot4 = floor(fract(g) * 997.0);
    }
    // Each book gets its own of everything, always the same. Where the listener has chosen which are in the mix, a book whose
    // own pick is out of it gets another that's in, by numbers its own pick doesn't use; every other book keeps what it had.
    float lot = floor(lampSeed * 997.0 + 0.5);
    float kind = mod(lot3, 14.0);                       // half from the first dozen, with flowers three times in fourteen, as there's most variety in them
    kind = mod(lot2 + lot4, 2.0) < 0.5 ? max(kind - 2.0, 0.0) : 12.0 + mod(lot3, 12.0);
    paperN = among(mod(lot3 + lot4, 2.0) < 0.5 ? mod(lot, 12.0) : 12.0 + mod(lot2, 12.0), MASK_wallpaper, lot2 + lot3);
    shelfN = among(mod(floor(lot / 12.0), 8.0), MASK_shelf, lot2 + lot4);
    ownGlass = 0.0;
    glassN = among(kind, MASK_glass, lot + lot2);
    markN = among(mod(floor(lot3 / 14.0), 24.0), MASK_bookmark, lot + lot2 + lot4);
    edgeN = among(mod(lot4, 12.0), MASK_edges, lot + lot3);
    catN = among(mod(floor(lot4 / 12.0), 12.0), MASK_cat, lot + lot2 + lot3);
    mouseN = among(mod(lot2, 10.0), MASK_mouse, lot3 + lot4);
    treatN = among(mod(floor(lot2 / 10.0), 8.0), MASK_treat, lot + lot3 + lot4);
    cheeseN = among(mod(floor(lot2 / 80.0) + lot3, 8.0), MASK_cheese, lot + lot2 + lot3 + lot4);
    mothN = among(mod(floor(lot4 / 7.0) + lot3 * 5.0, 12.0), MASK_moth, lot2 + lot3 * 2.0 + lot);
    // The themed packs: the ordinary designs and each pack get their shares of the books, as the listener has set them, for each kind
    // of thing by itself. Whoever has nothing of that kind stands aside, and what's left is shared out again.
DRAW_wallpaper
DRAW_glass
DRAW_cat
DRAW_mouse
DRAW_treat
DRAW_bookmark
DRAW_moth
    // An author who has designs of their own gets one of those, whether or not the pack's on, short of any the listener's turned out.
    if (byAuthor > 0.5 && who > 0.5) {
        float whosePack = 0.0; float own_wallpaper = 0.0; float own_glass = 0.0; float own_cat = 0.0; float own_mouse = 0.0; float own_treat = 0.0; float own_bookmark = 0.0; float own_moth = 0.0;
OWN_author
        if (own_wallpaper > 0.5) { paperN = OWN_wallpaper; }
        if (own_glass > 0.5) { glassN = OWN_glass; ownGlass = 1.0; }
        if (own_cat > 0.5) { catN = OWN_cat; }
        if (own_mouse > 0.5) { mouseN = OWN_mouse; }
        if (own_treat > 0.5) { treatN = OWN_treat; }
        if (own_bookmark > 0.5) { markN = OWN_bookmark; }
        if (own_moth > 0.5) { mothN = OWN_moth; }
    }
    SHEET
    front = width < height * 0.95 ? 1.0 : 1.55;

    // Drawing is what costs battery, so what moves slowly moves in small steps, all on the same frames. The dust, the moth,
    // the cat and the pages hold still below 20% off the charger (or always, or never: the listener's choice), in the dark
    // with the lamp out, and once the book's been left paused for ten minutes.
    if (!hasBattery || charging || battery > 0.25) { sparing = false; }
    else if (battery < 0.2) { sparing = true; }
    if (saver > 1.5) { sparing = false; }
    else if (saver > 0.5) { sparing = true; }
    pausedFor = playing || buffering ? 0.0 : min(pausedFor + realDt, 601.0);
    resting = sparing || (lampOff > 0.5 && out01 > 0.99) || (dozeOff > 0.5 && pausedFor > 600.0);
    float pace = gentle > 0.5 ? 0.5 : 1.0;
    if (!resting) { tick30 = floor(realTime * 30.0 * pace) / (30.0 * pace); tick15 = floor(realTime * 15.0 * pace) / (15.0 * pace); }

    // The lamp takes the room the book leaves over it: clear of its pages and the chains, and of the buttons in the corners.
    bool tall = width < height * 0.95;
    bool shortish = height < (tall ? 700.0 : 480.0);
    if (bookH > 1.0 && stageW > 1.0) {
        float roomW = min((bookY - stageY - 98.0) * 1.593, stageW - 124.0);
        lampTier = shortish ? 5.0 : roomW >= 290.0 ? 4.0 : (roomW >= 248.0 ? 3.0 : (roomW >= 208.0 ? 2.0 : (roomW >= 172.0 || tall ? 1.0 : 0.0)));
    }
    lampW = lampTier > 4.5 ? 136.0 : lampTier > 3.5 ? 290.0 : (lampTier > 2.5 ? 248.0 : (lampTier > 1.5 ? 208.0 : (lampTier > 0.5 ? 172.0 : 136.0)));
    lampH = lampW * 108.0 / 172.0;
    lampX = stageX + (stageW - lampW) * 0.5;
    lampY = stageY - (lampTier > 4.5 ? 50.0 : 0.0);

    // 4. The lamp: full while reading, low while paused, out when the chain's been pulled.
    float want = lampOff > 0.5 ? 0.0 : ((playing || buffering || dimPaused < 0.5) ? 1.0 : 0.72);
    if (skin.changed(lampOff)) { swingV += motion > 0.5 ? 1.5 : 0.0; if (lampOff < 0.5) { flick = 0.55; } }
    flick = max(flick - realDt, 0.0);
    float catching = flick > 0.0 ? 0.35 + 0.65 * step(0.45, skin.hash(floor(flick * 20.0))) : 1.0;
    light = skin.ease(want, 5.0) * catching;
    out01 = skin.ease(lampOff > 0.5 ? 1.0 : 0.0, 5.0);

    // Sliding along the stars. They go with the finger, and stay where it left them until the player has the rating too.
    bool turnedTo = slidOn != track.title.hash() + float(queuePosition); slidOn = track.title.hash() + float(queuePosition);
    if (turnedTo) { slidHold = 0.0; sliding = false; }
    if (dialTouch > 0.5) {
        float steps = dialTurn < 0.0 ? ceil(dialTurn) : floor(dialTurn);
        if (!sliding) { sliding = true; slidStep = turnedTo ? steps : 0.0; slid = slidHold > 0.0 ? slid : max(float(rating), 0.0); slidHold = 0.0; }
        if (steps != slidStep) { slid = clamp(slid + (steps - slidStep) * (ratingStyle == 2 ? 1.0 : 2.0), 0.0, 10.0); slidStep = steps; slidHold = 1.5; }
    } else { sliding = false; slidHold = slid == max(float(rating), 0.0) ? 0.0 : max(slidHold - realDt, 0.0); }
    starsNow = slidHold > 0.0 ? slid : float(rating);
    // Movement. The lamp swings on its cord when its chain is pulled or a book lands; a new book drops onto the shelf.
    float h = min(realDt, 0.033);
    swingV += (-30.0 * swing - 1.9 * swingV) * h;
    swing += swingV * h;
    if (abs(swing) < 0.002 && abs(swingV) < 0.012) { swing = 0.0; swingV = 0.0; }
    if (newBook) { arriving = true; }
    if (arriving && artCurrent && a.length > 0 && bookH > 1.0) {
        arriving = false;
        if (motion > 0.5) { hopY = -min(bookH * 0.35, 130.0); hopV = 0.0; }
    }
    if (hopY < 0.0 || hopV < 0.0) {
        hopV += 1900.0 * h;
        hopY += hopV * h;
        if (hopY >= 0.0) {
            if (hopV > 220.0) { puff = 0.0001; swingV += 0.12 * clamp(hopV / 500.0, 0.0, 1.0); }
            hopY = 0.0;
            hopV = hopV > 170.0 ? -hopV * 0.3 : 0.0;
        }
    }
    puff = puff > 0.0 && puff < 1.0 ? puff + h : 0.0;

    // Pages: one goes over every six to nine seconds while reading (sooner if the chapter's so short that the
    // pages would have far to go), a few on a skip or a new chapter, a riffle under a finger.
    float jump = position - lastPos;
    lastPos = position;
    bool fresh = skin.changed(track.title);
    if (playing) { readFor += h; }
    if (motion > 0.5) {
        if (scrubbing > 0.5) { turnTo += clamp(jump / max(duration, 1.0) * 60.0, -3.0, 3.0); }
        else {
            turnTo = floor(turnTo + 0.5);
            if (fresh) { turnTo += 3.0; flut = 1.0; }
            else if (abs(jump) > 4.0) { turnTo += jump > 0.0 ? 2.0 : -2.0; }
            else if (!resting && readFor > max(min(6.0 + 3.0 * skin.hash(turnTo + 0.7), 7.0 * duration / max(width, 1.0)), 2.5)) { turnTo += 1.0; readFor = 0.0; }
        }
    }
    float togo = abs(turnTo - turned);
    float step0 = h * (togo > 1.01 || flut > 0.0 || scrubbing > 0.5 ? 1.9 * max(1.0, togo * 1.6) : 1.15);
    turned = abs(turnTo - turned) <= step0 ? turnTo : turned + sign(turnTo - turned) * step0;
    turn = turned;
    // The open pages lie still while one's being read and move on with the page that goes over.
    float off = abs(progress - fold);
    if (motion < 0.5 || resting || scrubbing > 0.5 || !playing || off > 0.04) { fold = progress; }
    else if (turned != turnTo) { fold += (progress - fold) * min(5.0 * h, 1.0); }
    flut = flut > 0.01 ? flut - flut * 2.6 * h : 0.0;

    // The moth goes round the lamp while there's a story on, and settles on the shade when it stops.
    // It rests there now and then too: half a minute's flying, then half a minute off, its wings slowly opening and closing.
    roam = playing ? mod(roam + realDt, 60.0) : 0.0;
    perch = skin.ease(playing && roam < 30.0 && !resting && critters > 0.5 ? 0.0 : 1.0, 1.6);
    if (skin.changed(tick30)) { mothT = time; }
    float mt = mothT * 0.9;
    float2 fly = flown(mt, lampW);
    if (mothN == 13.0) { float leg = mod(floor(mothT), 9.0); pushT = fract(mothT); float3 from = shoved(leg); push = from.z; wayW = max(96.0, lampW * 0.56) / 96.0; fly = mix(from.xy, shoved(mod(leg + 1.0, 9.0)).xy, 1.0 - pow(1.0 - pushT, 1.7)) * float2(wayW, 1.0); }
    coverTop = bookY - stageY - (tall ? 93.0 : 65.0);
    wayY = lampH + 34.0 - (tall ? 108.0 : 80.0) + lampY - stageY;
    mothX = mix(fly.x, lampW * 0.41, perch);
    mothY = mix(wayY + fly.y, lampH * 0.44 - (tall ? 108.0 : 80.0) + lampY - stageY, perch);

    // What comes out later is drawn once beforehand, out of sight behind the cover, a piece at a time after a new book's landed.
    float petsAre = mouseN * 100.0 + treatN + 1.0; bool other = petsAre != petsWas; petsWas = petsAre; if (other || !ready) { settled = 0.0; } settled = min(settled + min(realDt, 0.05), 3.0);
    rehearse = pets < 0.5 ? 0.0 : (settled > 1.6 && settled < 1.8 ? 1.0 : (settled > 2.2 && settled < 2.4 ? 2.0 : 0.0));
    // The mouse comes out from behind the book once it's been paused a few seconds. The cat hears it a moment later, opens
    // its eyes and looks down at it, and dozes off again when it's gone. With the lamp out the mouse stays in.
    still = playing || buffering || lampOff > 0.5 || pets < 0.5 ? 0.0 : min(still + realDt, 3.0);
    mouseOut = skin.ease(still >= 3.0 ? 1.0 : 0.0, still >= 3.0 ? 3.0 : 9.0);
    stir = mouseOut > 0.5 ? min(stir + realDt, 0.7) : max(stir - realDt * 0.45, 0.0);
    if (stir >= 0.7) { woken = true; }
    if (stir <= 0.0) { woken = false; }
    catGaze = skin.ease(woken ? 1.0 : 0.0, 5.0);
    catEyes = max(catGaze, out01);
    petTime = light > 0.02 ? tick15 : 0.0;        // nothing stirs in the dark, so the skin can rest

    // 5. Colours: the wall from the cover unless the listener has painted it, the lamp and ribbon from its accent.
    //    The palette leads with a cover's brightest specks, so first look over the whole of it: one with hardly any
    //    colour gets a room in greys, and keeps a colour only where there's a proper patch of it.
    float leadIs = skin.hue(artAccent) + 3.0 * skin.sat(artAccent) + 7.0 * skin.lum(artAccent) + 1.0; bool newLead = leadIs != leadWas; leadWas = leadIs;
    if (newArt || !looked) {
        looked = true;
        float some = 0.0;
        float much = 0.0;
        float sum = 0.0;
        float bright = 0.0;
        float3 mean = float3(0.0);
        coverLum = 0.0;
        for (int i = 0; i < 196; i++) {
            float3 c = float4(skin.art((mod(float(i), 14.0) + 0.5) / 14.0, (floor(float(i) / 14.0) + 0.5) / 14.0)).rgb;
            float chroma = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
            some += chroma > 0.085 ? 1.0 : 0.0;
            much += chroma > 0.28 ? 1.0 : 0.0;
            mean += c * chroma;
            sum += chroma;
            bright += max(c.r, max(c.g, c.b));
            coverLum += dot(c, float3(0.3, 0.59, 0.11)) / 196.0;
        }
        grey = 1.0 - smoothstep(0.14, 0.30, some / 196.0);
        spot = smoothstep(0.010, 0.035, much / 196.0);
        faded = spot < 0.5 && sum < 0.26 * bright ? 1.0 : 0.0;
        mean = mean / max(sum, 0.001);
        tone = skin.rgb(mean.r, mean.g, mean.b);
    }
    if (newArt || newLead || !ready) {
        // The lamp's glass: the cover's three strongest colours, each apart from the ones before, out of 25 places on it;
        // classic ruby, amber and green without any. It's never given a colour the cover hasn't got: what's missing is a pale and a
        // deep shade of the first, and on a faded cover the first is a soft one too.
        float3 k1 = hsvOf(float4(artAccent).rgb); float3 k2 = float3(0.0); float3 k3 = float3(0.0); float b1 = 9.0; float b2 = -1.0; float b3 = -1.0;
        if (worth(k1) <= 0.12) { b1 = -1.0; k1 = float3(0.0); }
        for (int i = 0; i < 25; i++) { float3 s = swatch(float(i)); float w = worth(s); if (w > b1) { b1 = w; k1 = s; } }
        for (int i = 0; i < 25; i++) { float3 s = swatch(float(i)); float w = worth(s) * smoothstep(0.03, 0.16, apart(s.x, k1.x)); if (w > b2) { b2 = w; k2 = s; } }
        for (int i = 0; i < 25; i++) { float3 s = swatch(float(i)); float w = worth(s) * smoothstep(0.03, 0.14, min(apart(s.x, k1.x), apart(s.x, k2.x))); if (w > b3) { b3 = w; k3 = s; } }
        bool none = b1 < 0.14 && skin.sat(tone) < 0.05; bool own2 = none || b2 >= 0.07; bool own3 = none || b3 >= 0.05;
        if (b1 < 0.14 && !none) { k1 = hsvOf(float4(tone).rgb); }
        else if (b1 < 0.14) { k1 = float3(0.985, 0.8, 0.8); }
        if (b2 < 0.07) { k2 = float3(own2 ? fract(k1.x + 0.09) : k1.x, 0.75, 0.9); }
        if (b3 < 0.05) { k3 = float3(own3 ? (apart(k1.x, 0.38) > 0.12 ? 0.38 : 0.08) : k1.x, 0.7, 0.65); }
        float3 g1 = rgbOf(float3(k1.x, clamp(k1.y * 1.25, 0.62, 0.90), 0.86)); float3 g2 = rgbOf(float3(k2.x, clamp(k2.y * 1.25, 0.58, 0.86), 0.93)); float3 g3 = rgbOf(float3(k3.x, clamp(k3.y * 1.25, 0.55, 0.85), 0.66));
        if (faded > 0.5) { g1 = rgbOf(float3(k1.x, 0.56, 0.80)); }
        if (!own2) { g2 = rgbOf(float3(k1.x, 0.24, 0.93)); }
        if (!own3) { g3 = rgbOf(float3(k1.x, 0.62, 0.42)); }
        float3 cr = mix(float3(1.0, 0.90, 0.68), rgbOf(float3(k1.x, 0.22, 1.0)), 0.30); float3 am = mix(float3(0.97, 0.72, 0.36), rgbOf(float3(k2.x, 0.50, 0.95)), 0.45);
        g1 = mix(g1, float3(0.34, 0.35, 0.38), grey * (1.0 - spot)); g2 = mix(g2, float3(0.80, 0.81, 0.83), grey); g3 = mix(g3, float3(0.21, 0.22, 0.25), grey); cr = mix(cr, float3(0.95, 0.94, 0.91), grey); am = mix(am, float3(0.62, 0.63, 0.65), grey);
        pane1 = skin.rgb(g1.r, g1.g, g1.b); pane2 = skin.rgb(g2.r, g2.g, g2.b); pane3 = skin.rgb(g3.r, g3.g, g3.b); paneC = skin.rgb(cr.r, cr.g, cr.b); paneA = skin.rgb(am.r, am.g, am.b);
    }
    color lead = skin.sat(art0) < 0.12 ? tone : art0;
    color wallT = skin.hsv(skin.hue(lead), clamp(skin.sat(lead), 0.12, 0.52), 0.58);
    wallT = skin.mixc(wallT, #b07038, 0.08);        // warmed a little, as if by the lamp
    wallT = skin.mixc(wallT, skin.hsv(0.08, 0.035, mix(0.34, 0.62, sqrt(coverLum))), grey);
    if (wallpaint == 1.0) { wallT = #3f6a58; }
    if (wallpaint == 2.0) { wallT = #3f5684; }
    if (wallpaint == 3.0) { wallT = #87423f; }
    if (wallpaint == 4.0) { wallT = #764565; }
    if (wallpaint == 5.0) { wallT = #99772f; }
    if (wallpaint == 6.0) { wallT = #86827c; }
    // The metal is one that suits the wall, a different one from book to book: bronze, brass or copper with a warm wall,
    // those or pewter or silver with a cool one, and pewter, silver or iron in a grey room.
    float pick = floor(lot2 / 80.0) * 3.0 + floor(lot3 / 168.0);
    float hue = skin.hue(wallT);
    float room = grey > 0.5 && wallpaint < 0.5 ? 2.0 : (hue > 0.2 && hue < 0.8 ? 1.0 : 0.0);
    float metals = MASK_metal;
    metalN = suited(pick, room);
    if (metals > 0.5 && !inMix(metals, metalN)) {
        // Another that suits the wall, or if none in the mix do, any that's in it.
        float fits = 0.0;
        for (int i = 0; i < 8; i++) { float m = suited(float(i), room); if (inMix(metals, m) && !inMix(fits, m)) { fits += floor(pow(2.0, m) + 0.5); } }
        metalN = among(metalN, fits > 0.5 ? fits : metals, lot + lot4);
    }
    metal = metalN < 0.5 ? #4d3724 : (metalN < 1.5 ? #705325 : (metalN < 2.5 ? #6e3a26 : (metalN < 3.5 ? #464649 : (metalN < 4.5 ? #6e6e71 : #211f1f))));
    gilt = metalN < 0.5 ? #d29a50 : (metalN < 1.5 ? #e8b458 : (metalN < 2.5 ? #dc875c : (metalN < 3.5 ? #aeafb3 : (metalN < 4.5 ? #d3d3d5 : (grey > 0.5 ? #b2b0ae : #c08d4c)))));
    if (metalN > 5.5) {
        metal = metalN < 6.5 ? #7a4a3e : (metalN < 7.5 ? #38584a : (metalN < 8.5 ? #2b323c : (metalN < 9.5 ? #7a6e54 : (metalN < 10.5 ? #2c1f15 : #a39a88))));
        gilt = metalN < 6.5 ? #e6a892 : (metalN < 7.5 ? #8cc0a2 : (metalN < 8.5 ? #8f9db2 : (metalN < 9.5 ? #e6d7b0 : (metalN < 10.5 ? #a87f4e : #efe7d6))));
    }
    color accT = skin.hsv(skin.hue(artAccent), clamp(skin.sat(artAccent), 0.35, 0.78), 0.86);
    accT = skin.mixc(accT, #cfcdc9, grey * (1.0 - spot));
    wallE = ready ? skin.mixc(wallE, wallT, 0.06) : wallT;
    accE = ready ? skin.mixc(accE, accT, 0.06) : accT;
    ready = true;
    accent = skin.mixc(accE, #a8682f, out01);
    shade = skin.mixc(accE, #1a1512, 0.42);
    board = skin.mixc(skin.art(0.97, 0.5), #2a2420, 0.25);
    ink = skin.mixc(#f6eedf, #b8804a, out01);
    quiet = skin.alpha(ink, 0.72);

    // 6. The contents page, which goes dark with the lamp.
    paper = skin.mixc(#e9e3d6, #17110d, out01);
    print = skin.mixc(#2a241e, #b8804a, out01);
    printQuiet = skin.mixc(#665b4e, #8a6440, out01);
    starLit = skin.mixc(#a8741c, #b8804a, out01);
    mark4 = accent;
    if (leafN == 1.0) { paper = skin.mixc(#e6d6b4, #120e0a, out01); print = skin.mixc(#33200f, #b8804a, out01); printQuiet = skin.mixc(#6b4e33, #8a6440, out01); starLit = skin.mixc(#9a4a22, #b8804a, out01); mark4 = skin.mixc(shade, accE, 0.55); }
    if (leafN == 2.0) { paper = skin.mixc(#1d120c, #0d0907, out01); print = skin.mixc(#2b2621, #b8804a, out01); printQuiet = skin.mixc(#5d5044, #8a6440, out01); starLit = skin.mixc(#a5302a, #b8804a, out01); mark4 = skin.mixc(#a5302a, #8a5a34, out01); }
    if (leafN == 4.0 || leafN == 6.0) { paper = leafN == 4.0 ? skin.mixc(board, #100c0a, 0.7) : #0a0f20; print = skin.mixc(skin.mixc(gilt, #fff6e2, 0.72), #b8804a, out01); printQuiet = skin.mixc(skin.mixc(gilt, #d8cdb8, 0.55), #8a6440, out01); starLit = skin.mixc(skin.mixc(gilt, #ffe2a0, 0.25), #a87038, out01); mark4 = skin.mixc(gilt, #8a5a34, out01); }
    if (leafN == 5.0) { paper = #1f2425; print = skin.mixc(#f1efe8, #b8804a, out01); printQuiet = skin.mixc(#b4b8b4, #8a6440, out01); starLit = skin.mixc(#f6d67c, #b8804a, out01); mark4 = skin.mixc(#f1efe8, #8a5a34, out01); }
    if (leafN == 7.0) { paper = skin.mixc(#d7dfc6, #0e100b, out01); print = skin.mixc(#22314e, #b8804a, out01); printQuiet = skin.mixc(#566076, #8a6440, out01); starLit = skin.mixc(#b0392f, #b8804a, out01); mark4 = skin.mixc(#4a4a50, #8a5a34, out01); }
    if (leafN == 3.0) { paper = #150c08; print = skin.mixc(#f3e6cd, #b8804a, out01); printQuiet = skin.mixc(skin.mixc(gilt, #cbb89a, 0.55), #8a6440, out01); starLit = skin.mixc(skin.mixc(gilt, #ffe2a0, 0.25), #a87038, out01); mark4 = skin.mixc(gilt, #8a5a34, out01); }
}

void onTap(Tap t) { if (motion > 0.5 && hopY == 0.0) { hopV = -330.0; hopY = -0.01; skin.haptic("tick"); } }
'''
def icon(name,size,color="=ink",**k): return {"type":"icon","icon":name,"color":color,"style":st(width=size,height=size),"hovered":{"color":"=accent"},**k}
center={"alignItems":"center","justifyContent":"center"}
def key(action,label,child,w=44,h=44,**k): return {"type":"button","action":action,"label":label,"style":{"width":w,"height":h,**center},"children":child if isinstance(child,list) else [child],**k}
def skip(d):
    return key("skip"+d,"Skip back" if d=="Back" else "Skip forward",[
      icon("track-skip-%s-alt"%d.lower(),40),
      {"type":"text","text":"{=skip%sSecs}"%d,"size":12,"weight":"600","lineHeight":16,"align":"center","color":"=ink","style":{"position":"absolute","left":0,"right":0,"top":21}}],56,56,haptic="tap")
clear="#00000000"
def chain(at,side,k):
    w,h=14*k,46*k
    return {"type":"button","action":"flip:lampOff","label":"Reading lamp","haptic":"tap","style":{"position":"absolute","left":at,"marginLeft":-22,"top":"92%","width":44,"height":max(52,h+4),"alignItems":"center"},
     "children":[{"type":"box","style":{"width":w,"height":h},"translateY":"=pressed ? 9.0 : 0.0","transition":{"translateY":0.16},"children":[
        {"type":"shader","shader":"chain","uniforms":{"light":"=light","gilt":"=gilt","side":side},"style":FILL},
        {"type":"box","fill":"#ffe0a0","opacity":0,"hovered":{"opacity":0.28},"radius":4*k,"style":{"position":"absolute","left":3*k,"top":34.6*k,"width":8*k,"height":8*k}}]}]}
def soft(tint,reach,corner,opacity,at):
    """A patch of light or shadow, fading `reach` either side of where a box placed `at` would end."""
    m={"margin"+k.capitalize():-reach for k in ("left","right","top","bottom") if k in at}
    return {"type":"shader","shader":"soft","uniforms":{"tint":tint,"soft":reach,"corner":corner},"opacity":opacity,"style":{"position":"absolute",**at,**m}}
def listkey(action,label,when,color="=quiet"):      # an icon like the others in its row; the label's for screen readers
    return key(action,label,icon("list-row",18,color),when=when)
# The lamp comes in five sizes, and the program picks the largest the space over the book has room for (lampTier).
# The last is the smallest again, hung half out of sight, for a phone on its side and other short windows.
LAMPS=[136,172,208,248,290,136]
def lamp(i):
    w=LAMPS[i]; h=w*108/172; k=min(max(w/172,0.92),1.35)
    # The shade hangs by its middle; the glass is drawn from the cover, in a pattern picked by the album's name.
    return {"type":"box","when":f"=lampTier == {i}.0","rotate":"=swing / skin.tau","translateX":"=-sin(swing) * 190.0","style":{"position":"absolute","top":-50 if i==5 else 0,"left":"50%","width":w,"height":h,"marginLeft":-w/2},
     "children":[
      {"type":"box","fill":"#0d0a08","style":{"position":"absolute","left":"49.4%","width":2,"top":-260,"height":260+h*0.115}},
      soft("=accE",42,50,"=0.30 * light",{"left":"4%","right":"4%","top":"24%","bottom":"4%"}),
      chain("26%",1,k),chain("74%",-1,k),
      soft("#ffdca0",15,4,"=light * 0.75",{"left":"14%","right":"14%","bottom":"2%","height":38})]}
def shade():
    """The glass, once for all five sizes: the size comes from whichever of the empty boxes in it is there."""
    return {"type":"box","style":{"position":"absolute","left":0,"right":0,"top":0,"alignItems":"center"},"children":[
     {"type":"box","rotate":"=swing / skin.tau","translateX":"=-sin(swing) * 190.0","translateY":"=lampTier == 5.0 ? -50.0 : 0.0","children":[
      *[{"type":"box","when":f"=lampTier == {i}.0","style":{"width":w,"height":w*108/172}} for i,w in enumerate(LAMPS)],
      *designs("glass","glassN",0,44,{"light":"=sqrt(light)","seed":"=lampSeed","pane1":"=pane1","pane2":"=pane2","pane3":"=pane3","paneC":"=paneC","paneA":"=paneA","metal":"=metal","grey":"=grey","spot":"=spot","signature":"=ownGlass"},radius=SOFT,density=3,style=FILL)]}]}
parts={
 "book":{"type":"box","as":"book","contain":True,"containAlign":"center end","style":{"width":"100%","height":"100%","aspectRatio":"art"},"children":[
   # The mouse is drawn for a moment as each book opens, while it's still out of sight behind the cover, so that it's ready to come out.
   {"type":"box","when":"=mouseOut > 0.01 || rehearse > 0.5","translateX":"=(1.0 - mouseOut) * 44.0","style":{"position":"absolute","left":-38,"bottom":-2,"width":56,"height":56},"children":[
     *designs("mouse","mouseN",0,19,{"book":"=accE","light":"=light","t":"=petTime"},when=" && (mouseOut > 0.01 || rehearse == 1.0)",style=FILL),
     *designs("treat","treatN",0,16,{"fur":"=mouseN","cheese":"=cheeseN","book":"=accE","light":"=light","t":"=petTime"},when=" && (mouseOut > 0.01 || rehearse == 2.0)",style=FILL)]},
   {"type":"box","waitFor":"art","translateY":"=hopY","style":FILL,"children":[
    soft("#000000",27,4,"=0.25 + 0.3 * light",{"left":-7,"right":-22,"top":10,"bottom":22}),
    {"type":"shader","shader":"pages","radius":SOFT,"density":3,"style":{"position":"absolute","left":0,"right":-84,"top":-84,"bottom":0},
     "uniforms":{"flutter":"=motion > 0.5 ? flut * 12.0 * abs(sin(realTime * 9.0)) : 0.0","through":"=floor(through * 300.0) / 300.0","board":"=board","ribbon":"=accE","gilt":"=gilt","edges":"=edgeN","depth":"=depth","light":"=light"}},
    *designs("mark","markN",0,34,{"flutter":"=motion > 0.5 ? flut * 12.0 * abs(sin(realTime * 9.0)) : 0.0","through":"=floor(through * 300.0) / 300.0","board":"=board","ribbon":"=accE","gilt":"=gilt","depth":"=depth","light":"=light"},radius=SOFT,density=3,style={"position":"absolute","left":0,"right":-84,"top":-84,"height":90}),
    {"type":"box","fill":"=skin.mixc(accE, #2a2420, 0.65)","radius":1.5,"style":FILL},
    # A book with no cover art has its name stamped on the cloth; art covers it.
    {"type":"box","style":{**FILL,"paddingHorizontal":"12%",**center},"children":[
      {"type":"text","text":"{=bookLine}","font":"serif","fallback":"serif","size":24,"lineHeight":30,"lines":4,"align":"center","color":"=skin.mixc(gilt, #f6eedf, 0.35)"}]},
    {"type":"art","fit":"contain","style":FILL,"radius":1.5},
    {"type":"shader","shader":"cover","uniforms":{"light":"=light"},"density":3,"style":FILL},
    {"type":"box","when":"=pets > 0.5","translateX":"=depth * 0.24","translateY":"=-depth * 0.108","style":{"position":"absolute","left":"7%","bottom":"100%","width":"66%","maxWidth":100,"height":60},
     "children":designs("cat","catN",0,19,{"light":"=light","t":"=petTime","open":"=catEyes","gaze":"=catGaze","glow":"=out01"},radius=SOFT,style=FILL)},
    {"type":"box","role":"button","label":"Cover","when":"!tv","cursor":"default","style":FILL}]}]},
 "names":{"type":"box","children":[
    {"type":"text","text":"{=headline}","font":"serif","fallback":"serif","size":32,"lineHeight":36,"lines":2,"color":"=ink","action":"menu","align":"$align"},
    {"type":"text","text":"{=bookLine}","size":16,"lineHeight":24,"lines":1,"color":"=ink","when":"=twoNames","action":"showAlbum","align":"$align","style":{"marginTop":4}},
    {"type":"text","text":"{artist}","size":16,"lineHeight":24,"lines":1,"color":"=quiet","action":"showArtist","align":"$align"}],"with":{"align":"left"}},
 "position":{"type":"box","children":[
    {"type":"box","style":{"height":56,"marginBottom":2},"children":[
      {"type":"shader","shader":"openbook","style":FILL,"uniforms":{"at":"=floor(fold * 1200.0 + 0.5) / 1200.0","turn":"=turn","spray":"=accE","board":"=board","shade":"=mix(0.26, 1.0, max(1.0 - out01, light))"}},
      {"type":"seek","color":clear,"track":clear,"style":{"position":"absolute","left":49,"right":49,"top":8,"bottom":0}}]},
    {"type":"box","style":{"flexDirection":"row","alignItems":"center"},"children":[
      {"type":"text","text":"{time}","size":14,"lineHeight":20,"color":"=quiet","align":"left","style":{"flex":1}},
      {"type":"text","text":"{=bookIndex + 1} of {=bookCount}, {=through|percent}","when":"=manyParts","size":14,"lineHeight":20,"color":"=ink","align":"center"},
      {"type":"text","text":"{=through|percent}","when":"=!manyParts","size":14,"lineHeight":20,"color":"=ink","align":"center"},
      # On a TV with the queue beside it, the menu key stands here: alone in its corner it leaves the player lopsided, and a
      # row of its own would come out of the cover.
      {**key("menu","Player menu",icon("more",18),40,20),"when":"=tv && queueAt > 0"},
      {"type":"text","text":"{end}","size":14,"lineHeight":20,"color":"=quiet","align":"right","style":{"flex":1}}]}]},
 "keys":{"type":"box","style":{"flexDirection":"row","alignItems":"center","justifyContent":"space-between","width":"100%","maxWidth":348,"alignSelf":"center"},"children":[
    key("prev","Previous chapter",icon("track-prev",22)),
    skip("Back"),
    {"type":"button","action":"toggle","label":"Play or pause","haptic":"tap","buffering":"spinner","style":{"width":72,"height":72,**center},"landscape":{"style":{"width":60,"height":60}},"children":[
       {"type":"box","style":FILL,"radius":36,"fill":"=skin.mixc(ink, #3a2614, out01)","hovered":{"fill":"=skin.mixc(accent, #4d3219, out01)"}},
       {"type":"icon","icon":"pause","color":"=skin.mixc(#1b1410, #c98f58, out01)","when":"=playing || buffering","style":{"width":28,"height":28}},
       {"type":"icon","icon":"play","color":"=skin.mixc(#1b1410, #c98f58, out01)","translateX":2,"when":"=!(playing || buffering)","style":{"width":28,"height":28}}]},
    skip("Forward"),
    key("next","Next chapter",icon("track-next",22))]},
 # Where the contents go beside the player, this puts them away and brings them back; where they're below, it goes down to them.
 "contentsKey":{"type":"box","when":"!tv","children":[
    listkey("flip:listHidden","Hide contents","=queueAt > 0","=accent"),
    listkey("flip:listHidden","Show contents","=queueAt == 0 && beside && listHidden > 0.5 && width >= 640.0 && height >= 400.0"),
    listkey("queue","Show contents","=queueAt == 0 && !(beside && listHidden > 0.5 && width >= 640.0 && height >= 400.0)")]},
 "outputs":{"type":"box","style":{"flexDirection":"row","alignItems":"center","gap":4},"children":[
    {"type":"box","when":"=!tv && !compactish && volumeControl < 2 && (width > 860.0 || width < height * 0.95)","style":{"flexDirection":"row","alignItems":"center","gap":8,"marginRight":8},"children":[
      {"type":"icon","icon":"volume-low","color":"=quiet","style":{"width":16,"height":16}},
      {"type":"volume","color":"=quiet","track":"=skin.alpha(ink, 0.2)","style":{"width":88,"height":28}}]},
    key("speakers","Speakers",icon("big-speaker",18,"=quiet"),when="=mesh && !tv"),
    key("cast","Play on another device",icon("chromecast",20,"=casting ? accent : quiet"),when="!tv")]},
}
program=program.replace("out bool twoNames, manyParts;","out bool twoNames, manyParts, compactish;").replace("    manyParts = ","    compactish = min(width, height) < 500.0;\n    manyParts = ")
root={"type":"box","style":{"flex":1},"fill":"#120d0a","children":[
  {"type":"shader","shader":"room","radius":SOFT,"bleed":True,"density":2,"style":FILL,"images":{"room":"pictures/room.webp"},"uniforms":{"wall":"=wallE","accent":"=accE",**{k:"="+k for k in ("sheetW","sheetH","sheetX","sheetY")},"paper":"=paperN","shelf":"=shelfN","front":"=front","gilt":"=gilt","grey":"=wallpaint > 0.5 ? 0.0 : grey","bookL":"=bookX","bookR":"=bookX + bookW","bookD":"=depth","back":"=shelfBack","air":"=max(-hopY, 0.0)","light":"=light","lampCx":"=lampX + lampW * 0.5 - sin(swing) * 230.0","lean":"=swing","wallCx":"=lampX + lampW * 0.5","lampCy":"=lampY + lampH * 0.92","lampHalf":"=lampW * 0.42","shelfTop":"=shelfY"}},
  {"type":"box","safe":"both","style":{"flex":1},"children":[
    {"type":"box","style":{"flex":1,"minHeight":0,"flexDirection":"column"},"landscape":{"style":{"flexDirection":"row"}},"children":[
      {"type":"box","as":"stage","style":{"flex":1,"minHeight":0,"minWidth":0},"landscape":{"style":{"flex":1.3}},"children":[
        {"type":"particles","when":"=puff > 0.0","count":22,"shape":"circle","style":{"position":"absolute","left":0,"right":0,"bottom":-8,"height":90},
         "particle":"void item(int i, int n, out Particle p) {\n  float k = float(i);\n  float s = k < 11.0 ? -1.0 : 1.0;\n  float a = skin.hash(k + 1.3);\n  float t = 1.0 - pow(1.0 - puff, 2.5);\n  float x = bookX - stageX + (s > 0.0 ? bookW : 0.0) + s * t * (18.0 + 60.0 * a);\n  p.x = x / nw;\n  p.y = 0.93 - t * (0.08 + 0.4 * skin.hash(k + 8.8));\n  p.size = 3.0 + 7.0 * a * t;\n  p.alpha = 0.32 * (1.0 - puff);\n  p.color = #d9c6a6;\n}"},
        *[lamp(i) for i in range(6)],shade(),
        {"type":"box","style":{"flex":1,"minHeight":0,"marginBottom":-6,"paddingTop":116,"paddingLeft":48,"paddingRight":60},"landscape":{"style":{"paddingTop":84,"paddingLeft":32,"paddingRight":52}},"children":[
          {"type":"box","when":"=width < height * 0.95 && height >= 700.0","style":{"height":60}},
          {"type":"box","when":"=width >= height * 0.95 && height >= 480.0","style":{"height":54}},
          # Wide windows with the height for it keep room for a middling lamp over a big square cover.
          {"type":"box","when":"=width >= height * 0.95 && height > 540.0","style":{"height":70}},
          {"type":"box","style":{"flex":1,"minHeight":0,"flexDirection":"row"},"children":[
            {"type":"box","style":{"flex":1,"minWidth":0,"minHeight":0},"children":[{"use":"book"}]}]}]},
        # Motes hang in the light in front of the book: specks that glint as they turn, and seven near enough to be out of focus, big and
        # faint, each of three rounds one on another for a soft edge. They're warmer up by the lamp, and go out of sight where its light ends.
        {"type":"particles","when":"=dust > 0.5 && light > 0.01","count":49,"shape":"circle","opacity":"=light","style":{"position":"absolute","left":"50%","marginLeft":-180,"width":360,"top":104,"bottom":0},
         "particle":"""void item(int i, int n, out Particle p) {
  bool near = i < 21; float ring = near ? mod(float(i), 3.0) : 0.0; float k = near ? floor(float(i) / 3.0) + 60.0 : float(i);
  float a = skin.hash(k + 3.1); float b = skin.hash(k + 17.7); float c = skin.hash(k + 5.5); float t = tick15;
  float down = fract(a + t * (near ? 0.010 : 0.003 + 0.005 * c) + 0.012 * sin(t * 0.21 + k * 1.7));
  float wide = 78.0 + 88.0 * down;
  float x = (b * 2.0 - 1.0) * wide + (near ? 16.0 : 8.0) * sin(t * (0.16 + 0.12 * c) + k * 2.4) + 4.0 * sin(t * 0.53 + k * 5.1);
  p.x = 0.5 + x / nw;
  p.y = down;
  float turn = 0.5 + 0.5 * sin(t * (0.5 + 0.9 * a) + k * 4.0); float glint = turn * turn; glint *= glint;
  float there = smoothstep(0.0, 0.08, down) * (1.0 - smoothstep(0.62, 1.0, down)) * (1.0 - smoothstep(0.55, 1.1, abs(x) / wide));
  p.size = near ? (7.0 + 5.0 * c) * (1.0 - 0.27 * ring) : 1.8 + 1.7 * c + 0.8 * glint;
  p.alpha = there * (near ? 0.055 + 0.045 * turn : 0.55 + 0.45 * glint);
  p.color = skin.mixc(#ffe3b0, #fffaf0, smoothstep(0.0, 0.5, down) * 0.7 + 0.3 * glint);
}"""},
        # A Coinshot's blue lines: straight from the coin to each of the metals, all dim but the one it's Pushed from, which is always dead
        # behind it. Each is ten strokes from the coin, every one longer than the last, so it fades with nowhere to see a join.
        {"type":"particles","when":"=mothN == 13.0 && critters > 0.5 && out01 < 0.99 && perch < 0.97","count":50,"shape":"line","opacity":"=(1.0 - out01) * (1.0 - perch)","style":{"position":"absolute","left":0,"right":0,"top":93,"height":100},"landscape":{"style":{"top":65}},
         "particle":"""void item(int i, int n, out Particle p) {
  float j = mod(float(i), 5.0); float l = floor(float(i) / 5.0); float before = shoved(mod(floor(mothT) + 8.0, 9.0)).z;
  float on = j == push ? smoothstep(0.0, 0.05, pushT) : (j == before ? 1.0 - smoothstep(0.0, 0.13, pushT) : 0.0);
  float2 at = float2(mothX - sin(swing) * 210.0, mothY + 15.0); float2 way = metal(j) * float2(wayW, 1.0) + float2(0.0, wayY + 15.0) - at; float far = max(length(way), 1.0);
  bool glow = l > 7.5; float part = glow ? (l - 7.0) * 0.30 : (l + 1.0) / 8.0; float2 dir = way / far; float reach = min(far, mix(55.0, 100.0, on)); if (dir.y > 0.01) { reach = min(reach, max(coverTop - 6.0 - at.y, 0.0) / dir.y); }      // never over the cover
  float2 end = at + dir * reach * part;
  p.x = 0.5 + at.x / nw; p.y = at.y / nh; p.x2 = 0.5 + end.x / nw; p.y2 = end.y / nh;
  p.size = (glow ? 5.0 : 1.2) + on * (0.6 + 1.2 * exp(-pushT * 7.0));
  p.alpha = glow ? 0.16 * on : mix(0.15, 0.32, on) * (1.35 - part);
  p.color = glow ? #4a9cff : skin.mixc(#62aaff, #c4e6ff, on);
}"""},
        *designs("moth","mothN",0,20,{"flap":"=perch > 0.98 ? 0.68 + 0.24 * sin(mothT * 2.2) : 0.5 + 0.5 * sin(mothT * 34.0)","beat":"=perch > 0.98 ? 0.0 : mothT","light":"=light"}," && critters > 0.5 && out01 < 0.99",
          opacity="=1.0 - out01",rotate="=perch > 0.98 ? -0.06 : 0.05 * sin(mothT * 2.3)",translateX="=mothX - sin(swing) * 210.0",translateY="=mothY",style={"position":"absolute","left":"50%","marginLeft":-15,"top":93,"width":30,"height":30},landscape={"style":{"top":65}})
        ]},
      {"type":"box","when":"landscape","style":{"flex":1,"minWidth":0,"justifyContent":"center","paddingRight":56,"paddingTop":44},"children":[{"use":"names"}]}]},
    {"type":"box","as":"shelf","style":{"height":25}},
    {"type":"box","style":{"paddingHorizontal":28,"paddingTop":20,"paddingBottom":4},"landscape":{"style":{"paddingTop":4,"paddingBottom":8,"paddingHorizontal":40}},"children":[
      {"type":"box","when":"portrait","style":{"width":"100%","maxWidth":520,"alignSelf":"center"},"children":[
        {"use":"names"},{"use":"position","style":{"marginTop":4}},{"use":"keys","style":{"marginTop":12}},
        {"type":"box","style":{"flexDirection":"row","alignItems":"center","justifyContent":"space-between","marginTop":8,"minHeight":44},"children":[{"use":"contentsKey"},{"type":"box","style":{"flex":1}},{"use":"outputs"}]}]},
      {"type":"box","when":"landscape","style":{"width":"100%"},"children":[
        {"use":"position"},
        {"type":"box","style":{"flexDirection":"row","alignItems":"center"},"children":[
          {"type":"box","style":{"flex":1,"minWidth":0,"alignItems":"flex-start"},"children":[{"use":"contentsKey"}]},
          {"use":"keys","style":{"width":332}},
          {"type":"box","style":{"flex":1,"alignItems":"flex-end"},"children":[{"use":"outputs"}]}]}]}]},
    {"type":"box","style":{"position":"absolute","left":8,"right":8,"top":0,"height":44,"flexDirection":"row","justifyContent":"space-between"},"safe":"top","children":[
      key("close","Close",icon("chevron-down",20,"=quiet"),when="!tv"),{"type":"box","style":{"flex":1}},key("menu","Player menu",icon("more",22),when="=!(tv && queueAt > 0)")]}]}]}
# Its rating, at the end of the line. One that's gone by (or is playing) without a rating shows empty stars, as a reminder; those to come show none.
stars=[{"type":"shader","shader":"stars","when":w,"style":{"flexShrink":0,"width":wide,"height":12,**at},
        "uniforms":{"rating":"=item.current ? starsNow : float(item.rating)","love":love,"lit":"=starLit","line":"=skin.alpha(starLit, item.rel > 0 && item.rating < 0 ? 0.0 : (item.current ? starsNow : float(item.rating)) < 0.0 ? 0.85 : 0.4)"}}
       for w,wide,love,at in (("=ratingStyle > 0 && (queueAt > 0 || width >= 600.0)",64,0,{"marginTop":8}),("=ratingStyle == 0",14,1,{"marginTop":8}),
         # on a phone they go under the time, to leave the names their room
         ("=ratingStyle > 0 && queueAt == 0 && width < 600.0",56,0,{"position":"absolute","right":0,"top":23,"height":11}))]
row={"type":"button","action":"play","style":{"minHeight":48,"justifyContent":"center"},"children":[
  {"type":"box","when":"=leafN == 0.0","fill":"=accent","opacity":0,"current":{"opacity":1},"style":{"position":"absolute","left":-18,"top":14,"width":6,"height":20}},
  {"type":"shader","shader":"sign","when":"=leafN == 1.0","uniforms":{"kind":1,"tint":"=mark4"},"opacity":0,"current":{"opacity":1},"style":{"position":"absolute","left":-40,"top":16,"width":34,"height":16}},
  {"type":"shader","shader":"sign","when":"=leafN == 2.0 || leafN == 5.0","uniforms":{"kind":2,"tint":"=mark4"},"opacity":0,"current":{"opacity":1},"style":{"position":"absolute","left":-12,"right":-12,"top":1,"bottom":-3},"rotate":-0.0015},
  {"type":"shader","shader":"sign","when":"=leafN == 3.0 || leafN == 4.0 || leafN == 6.0","uniforms":{"kind":3,"tint":"=mark4"},"opacity":0,"current":{"opacity":1},"style":{"position":"absolute","left":-10,"right":0,"top":7,"bottom":7}},
  {"type":"shader","shader":"sign","when":"=leafN == 7.0","uniforms":{"kind":5,"tint":"=mark4"},"opacity":0,"current":{"opacity":1},"style":{"position":"absolute","left":-24,"top":15,"width":22,"height":18}},
  {"type":"box","when":"=leafN == 2.0 || leafN == 7.0","fill":"=skin.alpha(#4a6f9a, 0.32 * (1.0 - 0.6 * out01))","style":{"position":"absolute","left":-12,"right":-12,"bottom":0,"height":1}},
  {"type":"box","style":{"flexDirection":"row","alignItems":"flex-start","gap":8},"children":[
    {"type":"text","when":"=leafN != 2.0 && leafN != 7.0","opacity":"=item.played ? 0.6 : 1.0","text":"{item.title}","font":"serif","fallback":"serif","size":20,"lineHeight":28,"lines":1,"color":"=print","hovered":{"color":"=printQuiet"},"style":{"flexShrink":1,"minWidth":0}},
    {"type":"text","when":"=leafN == 7.0","opacity":"=item.played ? 0.6 : 1.0","text":"{item.title}","font":"italic","fallback":"serif","size":20,"lineHeight":28,"lines":1,"color":"=print","hovered":{"color":"=printQuiet"},"style":{"flexShrink":1,"minWidth":0}},
    {"type":"text","when":"=leafN == 2.0","opacity":"=item.played ? 0.78 : 1.0","text":"{item.title}","font":"typewriter","fallback":"serif","size":15,"lineHeight":20,"lines":2,"color":"=print","hovered":{"color":"=printQuiet"},"style":{"flexShrink":1,"minWidth":0,"marginTop":4}},
    {"type":"box","when":"=leafN == 2.0 || leafN == 7.0","style":{"flex":1,"minWidth":8}},
    {"type":"shader","opacity":"=item.played ? 0.6 : 1.0","shader":"leader","when":"=leafN != 2.0 && leafN != 7.0","uniforms":{"dot4":"=printQuiet"},"style":{"flex":1,"minWidth":20,"height":4,"marginTop":16}},
    {"type":"box","style":{"height":28,"flexShrink":0,"minWidth":36},"children":[{"type":"text","opacity":"=item.played ? 0.6 : 1.0","text":"{item.duration}","size":14,"lineHeight":28,"color":"=printQuiet","align":"right","style":{"height":28}}]},
    *stars]},
  {"type":"text","when":"=!item.sameAlbum","text":"{item.album}, {item.artist}","size":14,"lineHeight":20,"lines":1,"color":"=printQuiet","style":{"marginTop":-4,"marginBottom":6}},
  {"type":"text","when":"=listenTogether > 0","text":"[Added by {item.addedBy}]","size":14,"lineHeight":20,"lines":1,"color":"=printQuiet","style":{"marginTop":-4,"marginBottom":6}}]}
# The playing chapter's own stars, large enough for a finger: tap one, or slide along them, which is how halves are given too.
big={"rating":"=starsNow","lit":"=starLit","line":"=skin.alpha(starLit, starsNow < 0.5 ? 0.85 : 0.4)"}
rate={"type":"box","when":"=!tv && queueLength > 0","style":{"flexDirection":"row","alignItems":"center","justifyContent":"space-between","gap":16,"minHeight":44,"marginBottom":4},"children":[
  *[{"type":"text","text":"Your rating","when":w,"font":f,"fallback":"serif","size":s,"lineHeight":24,"color":"=printQuiet"} for w,f,s in (("=leafN != 2.0 && leafN != 7.0","serif",18),("=leafN == 2.0","typewriter",14),("=leafN == 7.0","italic",18))],
  *[{"type":"dial","when":w,"motion":"horizontal","targets":"rate","detent":[step],"haptic":"tick","label":"Rating","style":{"width":150,"height":44,"flexDirection":"row"},"children":[
    {"type":"shader","shader":"stars","uniforms":{**big,"love":0},"style":{"position":"absolute","left":0,"top":9,"width":150,"height":26}},
    *[{"type":"button","action":f"rate:{2*i}","haptic":"tap","label":f"Rate {i} of 5","style":{"width":30,"height":44},"children":[]} for i in range(1,6)]]} for w,step in (("=ratingStyle == 1",30),("=ratingStyle == 2",15))],      # (the step counts only as a list, and as a plain number, not a sum)
  {"type":"button","when":"=ratingStyle == 0","action":"rate","haptic":"tap","label":"Love this chapter","style":{"width":44,"height":44,"alignItems":"center","justifyContent":"center"},"children":[
    {"type":"shader","shader":"stars","uniforms":{**big,"love":1},"style":{"width":26,"height":26}}]}]}
below={"type":"box","fill":"=paper","style":{"paddingHorizontal":36,"paddingTop":36,"paddingBottom":56},"styleBeside":{"flex":1,"paddingTop":36,"paddingBottom":30},"children":[
  {"type":"box","fill":"=paper","bleed":True,"style":FILL},
  *designs("leaf","leafN",1,8,{"dark":"=out01","beside":"=float(queueAt)","grey":"=grey","accent":"=accE","gilt":"=gilt","cloth":"=board"},radius=SOFT,style=FILL),
  {"type":"box","style":{"width":"100%","maxWidth":560,"alignSelf":"center"},"styleBeside":{"flex":1,"maxWidth":100000},"children":[
    {"type":"box","when":"=leafN == 0.0 || leafN == 3.0 || leafN == 5.0 || leafN == 7.0","children":[
      {"type":"text","text":"Contents","font":"serif","size":32,"lineHeight":40,"color":"=print"},
      {"type":"text","text":"{=bookLine}","size":14,"lineHeight":20,"lines":2,"color":"=printQuiet","style":{"marginBottom":16}}]},
    {"type":"box","when":"=leafN == 1.0 || leafN == 4.0 || leafN == 6.0","style":{"alignItems":"center","marginBottom":10},"children":[
      {"type":"text","text":"{=bookLine}","font":"italic","fallback":"serif","size":16,"lineHeight":22,"lines":2,"align":"center","color":"=printQuiet"},
      {"type":"text","text":"Contents","font":"serif","size":32,"lineHeight":40,"align":"center","color":"=print"},
      {"type":"shader","shader":"sign","uniforms":{"kind":4,"tint":"=starLit"},"style":{"width":150,"height":14}}]},
    {"type":"box","when":"=leafN == 2.0","style":{"paddingTop":10},"children":[
      {"type":"text","text":"{=bookLine}","font":"typewriter","fallback":"serif","size":20,"lineHeight":26,"lines":2,"color":"=print"},
      {"type":"text","text":"{artist}","font":"typewriter","fallback":"serif","size":14,"lineHeight":20,"lines":1,"color":"=printQuiet"},
      {"type":"box","style":{"flexDirection":"row","marginTop":12,"marginBottom":4},"children":[
        {"type":"text","text":"CONTENTS","size":12,"weight":"600","lineHeight":16,"tracking":1.5,"color":"=mark4","style":{"flex":1}},
        {"type":"text","text":"READ","when":"=ratingStyle > 0","size":12,"weight":"600","lineHeight":16,"tracking":1.5,"color":"=mark4"}]},
      {"type":"box","fill":"=mark4","style":{"height":1.5,"marginHorizontal":-12}},{"type":"box","fill":"=mark4","style":{"height":0.75,"marginTop":2,"marginHorizontal":-12}}]},
    rate,
    {"type":"text","when":"=listenTogether > 0","text":"{party}[ · {partyStatus}]","size":14,"lineHeight":20,"lines":1,"color":"=printQuiet","style":{"marginBottom":12}},
    {"type":"box","scrolls":True,"follow":"current","followAlign":"center","styleBeside":{"flex":1},"style":{},"children":[
      {"type":"repeat","of":"queue","from":"=listenTogether > 0 ? 1.0 : (queueAt > 0 ? -60.0 : -8.0)","pool":False,"item":row},
      {"type":"text","when":"=listenTogether > 0 && poolSongs > 0","text":"Waiting for a turn","font":"serif","size":20,"lineHeight":28,"color":"=print","style":{"marginTop":20,"marginBottom":8}},
      {"type":"repeat","of":"queue","from":"pool","item":row}]}]}]}
# A set that each book picks from: one line in the settings, and a switch for every option once the listener asks to choose.
# Options are kept by their place in the list, so new ones go at the end.
mixes={}
def mix(key,label,names,group):
    on={"dependsOn":{"key":"mix_"+key,"op":"eq","value":1,"unmet":"hide"}}; mixes[key]=len(names)
    return [{"key":"mix_"+key,"type":"enum","label":label,"group":group,"default":0,"options":[{"value":0,"label":"Everything"},{"value":1,"label":"Only the ones I choose"}]}]+[
        {"key":f"{key}_{i}","type":"bool","label":n,"group":group,"default":True,**on} for i,n in enumerate(names)]
# Packs of extras from particular books, off until they're wanted, but for Classics, which suits any reading room: one line in the settings each, which opens into a switch for
# everything in the pack once the listener asks to choose. themes() lists what's in a pack, and goes inside its pack().
# Extras are kept by their number within their kind, which is also their place in the shaders, so new ones and new packs go at the
# end: one added to an earlier pack says which number it starts from.
extras={}; packs={}
def themes(key,names,n0=None):
    if n0 is None: n0=extras.get(key,0)
    extras[key]=max(extras.get(key,0),n0+len(names))
    return [(key,n0+i,n) for i,n in enumerate(names)]
def pack(key,label,note,*kinds,on=0):
    packs[key]=sorted((x for k in kinds for x in k),key=lambda x:["wallpaper","glass","cat","mouse","treat","bookmark","moth"].index(x[0]))
    return [{"key":"pack_"+key,"type":"enum","label":label,"group":"Themed packs","default":on,**({"description":note} if note else {}),"options":[{"value":0,"label":"Off"},{"value":1,"label":"On"},{"value":2,"label":"On, only the ones I choose"}]}]+[
        {"key":f"theme_{k}_{i}","type":"bool","label":n,"group":"Themed packs","default":True,"dependsOn":{"key":"pack_"+key,"op":"eq","value":2,"unmet":"hide"}} for k,i,n in packs[key]]
# Whose books get which designs: the pack, how the author's known (by: the author's name, a: the book's, both in small letters),
# and their designs. Whole names, since there's more than one Wells and more than one Irving. New ones go anywhere.
def named(*parts): return " && ".join(f'by.contains("{x}")' for x in parts)
def either(field,*names): return "("+" || ".join(f'{field}.contains("{x}")' for x in names)+")"
ALL=None
AUTHORS=[
  ("cosmere",named("brandon","sanderson"),ALL),
  ("dcc",named("dinniman"),ALL),
  ("classics",named("alexand","dumas"),{"wallpaper":[5],"glass":[5],"mouse":[2]}),
  ("classics",named("steinbeck"),{"wallpaper":[6],"glass":[6],"bookmark":[2]}),
  ("classics",named("cervantes"),{"wallpaper":[7],"mouse":[5]}),
  ("classics",named("jules","verne"),{"wallpaper":[8],"mouse":[4]}),
  ("classics",named("bram","stoker"),{"wallpaper":[9],"cat":[5],"moth":[3]}),
  ("classics",named("herman","melville"),{"glass":[7],"bookmark":[3]}),
  ("classics",named("scott","fitzgerald"),{"glass":[8],"treat":[4]}),
  ("classics",named("lewis","carroll"),{"glass":[9],"cat":[3],"treat":[2],"moth":[5]}),
  ("classics",named("lovecraft"),{"wallpaper":[13],"glass":[13],"mouse":[7],"bookmark":[7]}),
  ("classics","(by.contains(\"edgar\") && by.contains(\"poe\") || by.contains(\"e. a. poe\") || by.contains(\"e.a. poe\"))",{"wallpaper":[14],"glass":[14],"cat":[4],"bookmark":[6],"moth":[2]}),
  ("classics",'(by == "homer" || by.starts("homer,") || by.starts("homer;") || by.starts("homer &") || by.starts("homer/") || by.ends(", homer") || by.contains("homer") && '+either("a","iliad","odyssey")+")",{"wallpaper":[15],"glass":[15],"mouse":[3]}),
  ("classics",'(by.contains("conan doyle") || by.contains("arthur") && by.contains("doyle"))',{"wallpaper":[16],"glass":[17],"mouse":[1],"bookmark":[5],"moth":[6]}),
  ("classics",'(by.contains("robert louis") || by.contains("r. l.") || by.contains("r.l.")) && by.contains("stevenson")',{"wallpaper":[17],"treat":[3]}),
  ("classics",'(by.contains("frank") || by.contains("l. f.")) && by.contains("baum")',{"glass":[16],"cat":[6]}),
  ("classics",either("by","h. g. wells","h.g. wells","h g wells","hg wells","herbert george wells","wells, h"),{"glass":[18],"mouse":[6]}),
  ("classics",named("washington","irving"),{"glass":[19],"treat":[5]}),
  ("classics",either("by","j. m. barrie","j.m. barrie","jm barrie","j m barrie","james matthew barrie","james barrie"),{"moth":[4]}),
  ("classics",either("a","arabian nights","thousand and one nights","1001 nights","1,001 nights"),{"wallpaper":[18],"bookmark":[4]})]      # nobody's, or everybody's
def share(key,label,default,**k): return {"key":"share_"+key,"type":"int","label":label,"group":"How often each turns up (%)","default":default,"min":0,"max":100,"step":5,**k}
def pick(key,label,names,group,first,**k):
    return {"key":key,"type":"enum","label":label,"group":group,"default":0,"options":[{"value":i,"label":n} for i,n in enumerate([first]+names)],**k}
def flag(key,label,group,on=True,**k): return {"key":key,"type":"bool","label":label,"group":group,"default":on,**k}
settings=[
  pick("wallpaint","Wall color",["Library green","Night blue","Oxblood","Mulberry","Mustard","Dove gray"],"The room","From the cover"),
  *mix("wallpaper","Wallpaper",["Garland stripe","Honeysuckle damask","Climbing roses","Peacock fans","Rose trellis","Sun and moon","Tartan","Bamboo","Moorish stars","Swallows","Toadstools","Ginkgo leaves","Rollers","Birch wood","Misty mountains","Flame stitch","Arches","Inlaid blocks","Stamped tin","Buttoned velvet","Willow boughs","Basketwork","Aran knit","Little town"],"The room"),
  *mix("shelf","Shelf",["Carved walnut","Inlaid mahogany","Old oak beam","Velvet runner","Burr walnut and ebony","Painted, egg and dart","Marble mantel","Lace runner"],"The room"),
  *mix("metal","Lamp metal",["Bronze","Brass","Copper","Pewter","Silver","Black iron","Rose gold","Verdigris","Gunmetal","Champagne gold","Antique bronze","Cream enamel"],"The room"),
  *mix("glass","Lamp glass",["Flowers","Peacock scales","Prairie lozenges","Dragonflies","Wisteria","Sunrise","Tulips","Grapevine","Butterflies","Moonlit sea","Cathedral windows","Honeycomb","Water lilies","Koi","Peacock feathers","Autumn trees","Pines and mountains","Star quilt","Glasgow roses","Plaited ribbons","Sailing boats","Balloons","Sunflowers","Deco fans"],"The room"),
  flag("dimPaused","Lower the lamp when paused","The room"),
  *mix("bookmark","Bookmark",["Satin ribbon","Card with a tassel","Metal moon","Stitched leather","Feather","Pressed flower","Old key","Railway ticket","Autumn leaf","Twisted cord","Paper fox","Sword","Strip of film","Pencil","Paintbrush","Treble clef","Ace of hearts","Lighthouse","Candle","Cat's tail","Toadstool","Fern","Arrow","Headphones"],"The book"),
  *mix("edges","Page edges",["Plain","Gilt","Sprayed","Sprinkled","Marbled","Rough cut","Faded","Painted view","Tooled gilt","Night sky","Striped","Combed marble"],"The book"),
  pick("leaf","Contents page",["Old book","Library card","Wood panel","Tooled cloth","School slate","Star chart","Ledger"],"The book","Plain",default=2),
  flag("pets","Cat and mouse","The animals",description="The mouse comes out when you pause."),
  *mix("cat","Cat",["Ginger","Silver tabby","Black","Tuxedo","Siamese","Calico","Blue","Brown tabby","White","Tortoiseshell","Ginger and white","Spotted"],"The animals"),
  *mix("mouse","Mouse",["Gray","White","Brown","Charcoal","Brown and white","Golden","Gray and white","Black and white","Blue","Russet"],"The animals"),
  *mix("treat","Mouse's treat",["Cheese","Strawberry","Biscuit","Book","Acorn","Cherries","Cupcake","Cocoa"],"The animals"),
  *mix("cheese","Cheese",["Swiss","Brie","Blue","Red wax","Cheddar","Sage","Cranberry","Smoked"],"The animals"),
  flag("critters","Show the moth","The animals"),
  *mix("moth","Moth",["Cream", "Luna", "Cecropia", "Rosy maple", "Garden tiger", "Emerald", "Cinnabar", "Ermine", "Elephant hawk-moth", "Blue morpho", "Monarch", "Firefly"],"The animals"),
  flag("byAuthor","Match the author","Themed packs",description="A book by an author from these packs always gets that author's designs, even if the pack is off."),
  *pack("cosmere","The Cosmere","Unofficial fan art, inspired by Brandon Sanderson's books.",
    themes("wallpaper",["Wallpaper: keeps in the mist (Mistborn)","Wallpaper: the Shattered Plains (Stormlight)","Wallpaper: moons and spores (Tress)","Wallpaper: the Steel Alphabet (Mistborn)","Wallpaper: the ten Surges (Stormlight)"]),
    themes("wallpaper",["Wallpaper: Urithiru (Stormlight)"],19),
    themes("glass",["Lamp: steel lines (Mistborn)","Lamp: ten gem spheres (Stormlight)","Lamp: hion lines (Yumi)","Lamp: the Steel Alphabet (Mistborn)","Lamp: the ten Surges (Stormlight)"]),
    themes("cat",["Cat: a Steel Inquisitor (Mistborn)","Cat: in a mistcloak (Mistborn)"],1),
    themes("mouse",["Mouse: a spren (Stormlight)"]),
    themes("treat",["Mouse's treat: an infused sphere (Stormlight)","Mouse's treat: a vial of metals (Mistborn)"]),
    themes("treat",["Mouse's treat: a vial with a bead of atium (Mistborn)"],7),
    themes("bookmark",["Bookmark: Nightblood (Warbreaker)","Bookmark: Oathbringer (Stormlight)"]),
    themes("bookmark",["Bookmark: Syl as a spear (Stormlight)"],9),
    themes("moth",["Moth: a windspren (Stormlight)","Moth: a Coinshot's coin (Mistborn)"])),
  *pack("classics","Classics","",
    themes("wallpaper",["Wallpaper: the Chateau d'If (The Count of Monte Cristo)","Wallpaper: the Salinas Valley (East of Eden)","Wallpaper: windmills (Don Quixote)","Wallpaper: the Nautilus (Twenty Thousand Leagues)","Wallpaper: bats and a crescent moon (Dracula)"],5),
    themes("glass",["Lamp: the Chateau d'If (The Count of Monte Cristo)","Lamp: light and dark mountains (East of Eden)","Lamp: the white whale (Moby-Dick)","Lamp: the green light (The Great Gatsby)","Lamp: cards and keys (Alice in Wonderland)"]),
    themes("wallpaper",["Wallpaper: tentacles, and what watches (Lovecraft)","Wallpaper: ravens in the bleak December (Poe)","Wallpaper: a painted pot (Homer)","Wallpaper: fingerprints (Sherlock Holmes)","Wallpaper: a treasure chart (Treasure Island)","Wallpaper: domes by night (The Arabian Nights)"],13),
    themes("glass",["Lamp: the thing in the sea (Lovecraft)","Lamp: a raven on a bust (Poe)","Lamp: a black ship (Homer)","Lamp: the road to the Emerald City (The Wizard of Oz)","Lamp: a window in Baker Street (Sherlock Holmes)","Lamp: tripods (The War of the Worlds)","Lamp: a jack-o'-lantern (Sleepy Hollow)"],13),
    themes("cat",["Cat: the Cheshire Cat (Alice in Wonderland)","Cat: the black cat (Poe)","Cat: the Count (Dracula)","Cat: the Cowardly Lion (The Wizard of Oz)"],3),
    themes("mouse",["Mouse: the detective (Sherlock Holmes)","Mouse: a musketeer (Dumas)","Mouse: a Greek in a crested helmet (Homer)","Mouse: a diver (Twenty Thousand Leagues)","Mouse: Don Quixote","Mouse: the Invisible Man (H. G. Wells)","Mouse: something with tentacles (Lovecraft)"],1),
    themes("treat",["Mouse's treat: Drink Me (Alice in Wonderland)","Mouse's treat: a doubloon (Treasure Island)","Mouse's treat: champagne (The Great Gatsby)","Mouse's treat: a pumpkin (Sleepy Hollow)"],2),
    themes("bookmark",["Bookmark: timshel (East of Eden)","Bookmark: a harpoon (Moby-Dick)","Bookmark: a flying carpet (The Arabian Nights)","Bookmark: a magnifying glass (Sherlock Holmes)","Bookmark: a raven's quill (Poe)","Bookmark: a tentacle (Lovecraft)"],2),
    themes("moth",["Moth: the Gold-Bug (Poe)","Moth: a bat (Dracula)","Moth: a fairy (Peter Pan)","Moth: a bread-and-butterfly (Alice in Wonderland)","Moth: a bee from Sussex (Sherlock Holmes)"]),on=1),
  *pack("dcc","Dungeon Crawler Carl","Unofficial fan art, inspired by Matt Dinniman's books.",
    themes("wallpaper",["Wallpaper: Carl's boxers","Wallpaper: Princess Donut","Wallpaper: loot boxes"],10),
    themes("glass",["Lamp: Princess Donut","Lamp: loot boxes, bronze to celestial","Lamp: washing day for Carl's boxers"],10),
    themes("cat",["Cat: Princess Donut"],0),
    themes("mouse",["Mouse: Carl"],8),
    themes("treat",["Mouse's treat: a loot box"],6),
    themes("bookmark",["Bookmark: dynamite"],8),
    themes("moth",["Moth: Samantha"],7)),
  share("standard","Standard",80,description="The odds for each thing in the room: wallpaper, lamp, cat and so on. They're weighed against each other, so they needn't add up to 100. A pack only counts while it's on."),
  share("cosmere","The Cosmere",5),
  share("classics","Classics",20),
  share("dcc","Dungeon Crawler Carl",5),
  pick("saver","Hold still to save battery",["Always","Never"],"Movement and battery","Below 20%",description="Stops the dust, moth, cat and page turns. The lamp and the book still answer to you."),
  flag("gentle","Gentler movement","Movement and battery",False,description="Dust and animals move a little less smoothly, which saves battery."),
  flag("dozeOff","Rest after ten minutes paused","Movement and battery"),
  flag("dust","Dust in the light","Movement and battery"),
  flag("motion","Swings, hops and page turns","Movement and battery")]
DRAWS={"wallpaper":("paperN","lot4 + lot2 * 2.0","floor(lot3 / 3.0) + lot * 2.0"),"glass":("glassN","lot2 + lot4 * 2.0","floor(lot4 / 3.0) + lot * 2.0"),"cat":("catN","lot + lot3 * 2.0","floor(lot2 / 3.0) + lot4"),"mouse":("mouseN","lot3 + lot2 * 2.0","floor(lot / 3.0) + lot4 * 2.0"),"treat":("treatN","lot4 + lot3 * 2.0","floor(lot / 5.0) + lot2 * 2.0"),"bookmark":("markN","lot2 + lot * 2.0","floor(lot3 / 5.0) + lot4 * 2.0"),"moth":("mothN","lot3 + lot4 * 3.0","floor(lot2 / 5.0) + lot3 * 2.0")}     # what's picked; the number that says whose it is; the number that says which of theirs
for key in DRAWS: assert sorted(i for items in packs.values() for k,i,_ in items if k==key)==list(range(extras[key])),"every number once: "+key
assert GLASS[-1][3]==mixes["glass"]+extras["glass"]
# What's in the draw is a number with a bit for each design, and a number here is only exact to 24 bits: so each pack has its own,
# counting its designs from 0 in order. OWN finds a design's place in its pack; number() writes the way back to its real number.
OWN={(k,p):sorted(i for kk,i,_ in items if kk==k) for p,items in packs.items() for k in DRAWS}
for (k,p),l in OWN.items(): assert len(l)<=24,f"{p} has more than 24 of {k}"
def number(k,p,j):
    out=None; l=OWN[k,p]
    for n in reversed(range(len(l))):
        if out is None: out=f"{j} + {l[n]-n}.0"; off=l[n]-n
        elif l[n]-n!=off: off=l[n]-n; out=f"({j} < {n}.5 ? {j} + {off}.0 : {out})"
    return f"{mixes[k]}.0 + {out}"
def chosen(k,p,l=None):      # the bits of the ones that are switched on, of l or of them all
    at=[(OWN[k,p].index(i),i) for i in (OWN[k,p] if l is None else l)]
    return f"pack_{p} > 1.5 ? "+" + ".join(f"theme_{k}_{i} * {2**j}.0" for j,i in at)+f" : {sum(2**j for j,_ in at)}.0"
for key,(var,whose,which) in DRAWS.items():
    first=mixes[key]; got=[]
    for p,items in packs.items():      # off, everything in it, or what's been chosen from it
        if OWN[key,p]: got.append((f"{key}_{p}",p,f"(pack_{p} < 0.5 ? 0.0 : ({chosen(key,p)}))"))
    none=" + ".join(f"{key}_{i}" for i in range(first))
    code=[f"    float w_{key} = mix_{key} > 0.5 && {none} < 0.5 ? 0.0 : share_standard;"]
    for v,p,bits in got: code+=[f"    float m_{v} = {bits};",f"    float w_{v} = m_{v} > 0.5 ? share_{p} : 0.0;"]
    code.append(f"    float at_{key} = (mod({whose}, 997.0) + 0.5) / 997.0 * (w_{key} + "+" + ".join(f"w_{v}" for v,_,_ in got)+f") - w_{key};")
    for v,p,_ in got: code+=[f"    if (at_{key} >= 0.0 && at_{key} < w_{v}) {{ float j_{v} = among(24.0, m_{v}, {which}); {var} = {number(key,p,'j_'+v)}; }}",f"    at_{key} -= w_{v}; if (at_{key} < 0.0) {{ at_{key} = -1000.0; }}"]
    assert program.count("DRAW_"+key)==1; program=program.replace("DRAW_"+key,"\n".join(code))
find=[]; own=[]
for n,(p,test,items) in enumerate(AUTHORS,1):
    items=items or {k:[i for kk,i,_ in packs[p] if kk==k] for k in DRAWS}
    for k,l in items.items(): assert all((k,i) in [(a,b) for a,b,_ in packs[p]] for i in l),(p,test)
    find.append(f"        {'else ' if n>1 else ''}if ({test}) {{ who = {n}.0; }}")
    own.append(f"        {'else ' if n>1 else ''}if (who < {n}.5) {{ "+f"whosePack = {list(packs).index(p)}.0; "+" ".join(f"own_{k} = {chosen(k,p,l)};" for k,l in items.items() if l)+" }")
program=program.replace("FIND_author","\n".join(find)).replace("OWN_author","\n".join(own))
STIR=[0.6180,0.7549,0.5698,0.8567]
for n,key in enumerate(DRAWS,1):
    var=DRAWS[key][0]; ways=[p for p in packs if OWN[key,p]]; out=number(key,ways[-1],"j_own")
    for p in reversed(ways[:-1]): out=f"(whosePack < {list(packs).index(p)}.5 ? {number(key,p,'j_own')} : {out})"
    assert program.count(f"{var} = OWN_{key};")==1; program=program.replace(f"{var} = OWN_{key};",f"float j_own = among(24.0, own_{key}, floor(fract(lot * {STIR[n%4]} + lot2 * {STIR[(n+1)%4]} + lot3 * {STIR[(n+2)%4]} + lot4 * {STIR[(n+3)%4]}) * 4096.0)); {var} = {out};")      # well stirred: a series' names are much alike
for key,n in mixes.items():
    bits=" + ".join(f"{key}_{i} * {2**i}.0" for i in range(n)); assert program.count("MASK_"+key)==1; program=program.replace("MASK_"+key,f"(mix_{key} > 0.5 ? {bits} : 0.0)")
TILES={0:(64, 54, 550, 574), 1:(128, 156, 650, 258), 2:(168, 150, 310, 258), 3:(58, 62, 430, 562), 4:(58, 82, 310, 562), 5:(152, 184, 2, 258), 6:(72, 72, 2, 928), 7:(96, 140, 586, 976), 8:(64, 64, 150, 928), 9:(120, 120, 406, 732), 10:(104, 120, 650, 732), 11:(88, 112, 406, 976), 12:(120, 120, 214, 2010), 13:(128, 120, 2, 2254), 14:(160, 120, 262, 2254), 15:(120, 120, 2, 2742), 16:(40, 60, 818, 2850), 17:(40, 60, 394, 2986), 18:(60, 60, 478, 2986), 19:(40, 52, 818, 2742), 20:(112, 120, 246, 2742), 21:(120, 120, 474, 2742), 22:(72, 60, 246, 2986), 23:(160, 120, 2, 2498), 24:(96, 120, 2, 1262), 25:(200, 150, 2, 3230), 26:(104, 120, 426, 1262), 29:(128, 120, 638, 1262), 30:(120, 120, 2, 1766), 31:(104, 120, 246, 1766), 32:(112, 120, 458, 1766), 33:(104, 120, 686, 1766), 34:(60, 60, 264, 1638), 35:(104, 120, 2, 2010), 36:(104, 120, 458, 2010), 37:(112, 120, 670, 2010), 38:(128, 120, 326, 2498), 39:(120, 120, 2, 2986), 40:(128, 120, 586, 2498), 41:(160, 120, 586, 2254), 42:(48, 96, 718, 2742), 43:(200, 150, 406, 3230)}      # the wallpapers in room.webp: how big in points, and where in pixels
program=program.replace("SHEET","\n    ".join(f"{'else ' if i else ''}if (paperN < {n}.5) {{ {' '.join(f'{k} = {x:.1f};' for k,x in zip(('sheetW','sheetH','sheetX','sheetY'),v))} }}" for i,(n,v) in enumerate(sorted(TILES.items()))))
if TEST:
    import shutil; os.makedirs(os.path.join(OUT,"pictures"),exist_ok=True); shutil.copyfile(os.path.join(os.path.dirname(HERE),"Audiobook Skin","pictures","room.webp"),os.path.join(OUT,"pictures","room.webp"))
from decorate import decorate
program=decorate(program,root,parts,settings,mixes)      # a room of the listener's own for a book
skin={"format":0,"name":NAME,"author":{"name":"Hyrulianwhovian & Claude"},"program":small(program),
 "settings":settings,
 "parts":parts,"root":root,"landscape":"root","below":below,"landscapeAt":0.95,"queueAt":"=beside && (tv || (listHidden < 0.5 && height >= 400.0)) ? right : below","queueBackdrop":"own","queueFade":40}
save(os.path.join(OUT,"skin.json"),json.dumps(skin,separators=(",",":"),ensure_ascii=False).encode("utf8"))
for n in os.listdir(os.path.join(OUT,"shaders")):
    if n.endswith(".sksl") and n[:-5] not in SHADERS: os.remove(os.path.join(OUT,"shaders",n))
if "--package" in sys.argv:
    import io,zipfile
    z=io.BytesIO()
    with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as f:
        f.write(os.path.join(OUT,"skin.json"),"skin.json")
        for n in sorted(os.listdir(os.path.join(OUT,"shaders"))):
            if n.endswith(".sksl"): f.write(os.path.join(OUT,"shaders",n),"shaders/"+n)
        f.write(os.path.join(OUT,"pictures","room.webp"),"pictures/room.webp")
    save(os.path.join(OUT,NAME+".plexampskin"),z.getvalue())
