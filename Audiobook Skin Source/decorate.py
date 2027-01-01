"""Decorate: a room of the listener's own for a book, kept by the skin itself.

A skin keeps, through restarts, the variables its keys change, one to a tap, each a plain number that's exact to 53 bits. A key can only
add one to a variable or set it to something fixed, so the program first sets it to one less than what's to be kept, and the tap does
the rest. Each kept book has up to four: nameN, ten letters of its title (kept by the key that opens Decorate), roomN, everything chosen for
it (kept by Keep), and moreN, nine letters from the middle of a longer title (kept by the Done that follows). A fourth, trimN, has the
choices there was no room for in roomN, and a mark of whose they are; when both have changed, Keep is followed by Keep the rest.
A slot's free while its roomN is 0 and it has no trimN for the book it names, or while its roomN is 1, which is a cleared one that had. A function can't change the program's variables, so it's all in main().
"""
import re
SLOTS=100      # books. It can go up; coming down would lose the last of them
TOP=9007199254740992      # 2 to the 53rd
# What can be chosen, how many numbers are set aside for it (these and their order can't change once people have kept rooms), and the
# variable it goes to. 0 is the book's own; the ordinary designs count up from 1, and the themed ones down from the last number, so
# that there's room for more of either.
KINDS=[("wallpaper","Wallpaper",64,"paperN"),("colour","Wall color",24,None),("glass","Lamp",64,"glassN"),("shelf","Shelf",16,"shelfN"),("bookmark","Bookmark",48,"markN"),("cat","Cat",40,"catN"),("mouse","Mouse",40,"mouseN"),("treat","Mouse's treat",32,"treatN"),("moth","Moth",32,"mothN")]
# The ones that came later, kept in trimN: (these can be added to, at the end only: there's space for two more)
TRIMS=[("edges","Page edges",24,"edgeN"),("metal","Lamp metal",24,None),("cheese","Cheese",24,"cheeseN"),("leaf","Contents page",24,"leafN"),("tone","Lamp colors",24,None)]
ORDER=["wallpaper","colour","metal","glass","tone","shelf","bookmark","edges","cat","mouse","treat","cheese","moth","leaf"]      # as they're gone through
FIRST=len(KINDS); MAIN=KINDS; KINDS=MAIN+TRIMS
TAGS=2**20      # whose a trimN is: idN, and 64 times one more than the remainder of nameN by 16381
K=len(KINDS)
ALL=1
for _,_,n,_ in MAIN: ALL*=n
IDS=64
MORE=38**9; ROWS=8
SAID=4      # pieces to a row for what's been chosen: every piece of a text costs something at every tick, even while the list is shut
ODD=37**10              # names from here up are numbers, not letters
assert ALL*IDS<=TOP//1.05 and 24**(len(TRIMS)+2)*TAGS<TOP
COLOURS=[("Library green","#3f6a58"),("Night blue","#3f5684"),("Oxblood","#87423f"),("Mulberry","#764565"),("Mustard","#99772f"),("Dove gray","#86827c"),
 ("Teal","#2f6c70"),("Sky","#5f86a4"),("Forest","#3c5a3c"),("Sage","#7d8e6c"),("Moss","#6b7038"),("Terracotta","#a5583c"),("Rust","#8a4526"),("Coral","#b4685c"),("Rose","#a85f72"),
 ("Plum","#5a3858"),("Lavender","#7c719e"),("Indigo","#3d4078"),("Chocolate","#59402f"),("Caramel","#a67a4a"),("Cream","#b5a689"),("Charcoal","#4a4a4e"),("Slate","#56677a")]
FILL={"position":"absolute","left":0,"right":0,"top":0,"bottom":0}

def names(settings,extras_first):
    got={"colour":{i+1:n for i,(n,_) in enumerate(COLOURS)}}
    for s in settings:
        if s["key"]=="leaf": got["leaf"]={o["value"]+1:o["label"] for o in s["options"]}
        m=re.fullmatch(r"(theme_)?(wallpaper|glass|shelf|bookmark|cat|mouse|treat|moth|edges|metal|cheese)_(\d+)",s["key"])
        if not m: continue
        n=s["label"]; i=int(m[3])
        if m[1]: n=re.sub(r"^[^:]*: ","",n); n=n[0].upper()+n[1:]
        got.setdefault(m[2],{})[i+(extras_first[m[2]] if m[1] else 0)+1]=n
    got["tone"]={1:"Matched to the room",2:"Its signature colors"}      # of a themed lamp
    got.setdefault("moth",{1:"Cream"})      # while there's only the one
    for k,_,room,_ in KINDS: assert len(got[k])<room and sorted(got[k])==list(range(1,len(got[k])+1)),k
    return got

def decorate(program,root,parts,settings,extras_first):
    N=SLOTS; have=names(settings,extras_first)
    def one(old,new,count=1):
        nonlocal program
        assert program.count(old)==count,(old,program.count(old)); program=program.replace(old,new)
    cells=[f"room{i}" for i in range(N)]+[f"trim{i}" for i in range(N)]      # what Keep keeps: the rooms, then the trimmings
    chain=lambda var,l: "".join(f'if ({var} < {n}.5) {{ return "{t}"; }} ' for n,t in l)
    decl="state float "+", ".join(f"room{i}, name{i}" for i in range(N))+", "+", ".join(f"more{i}, trim{i}" for i in range(N))+";\n"
    decl+=f"""state float keptR[{N}]; state float keptT[{N}]; state float keptM[{N}]; state float keptX[{N}]; state float rowAt[{ROWS+1}];      // what's kept, as it was when last looked at
state float tl[80]; state float d[{K}]; state float kept8[{K}]; state float partly;      // partly: one of a book's two numbers is kept, and the other's still to be
state float view;                    // 0 reading, 1 decorating, 2 going through the kept rooms, 3 one cleared, and this book to have its place
state float cmd;                     // what's been tapped, for main() to do
state float slot = -1.0, going = -1.0, primed = -1.0, aimRoom;      // primed: the slot whose room is one short of aimRoom, waiting for a tap
state float turnedOver = 1.0, slotWas, goingWas, primedWas, namedWas;      // Before Plexamp 5.1, whatever starts at a value goes back to it when the player's turned on its side: these put it right (each is one more, so nothing yet is 0)
state float begun, used, kindN, sure, idN, nameN, looks, namedAt = -1.0, namedFor, moreN, letters, moreAt, page;
out float leafN, wallTint, pri, showMouse, commitName, commitRoom, commitMore, canDeco, rowsN, listFrom;
state float {", ".join(f"rs{i}" for i in range(ROWS))}, drawn; state float dg[20];
// The list's words. A text's worked out every frame, even one that isn't showing, so these are made once, when the list changes.
state string ch[{(ROWS+1)*20}]; state string bit[{ROWS*SAID}];
out string kindName, designName, priText;
"""
    funcs="float roomAt(float i) { "+"".join(f"if (i == {i}.0) {{ return {c}; }} " for i,c in enumerate(cells))+"return 0.0; }\n"
    funcs+="float titleAt(float i) { "+"".join(f"if (i == {i}.0) {{ return name{i}; }} " for i in range(N))+"return 0.0; }\n"
    funcs+="float middleAt(float i) { "+"".join(f"if (i == {i}.0) {{ return more{i}; }} " for i in range(N))+"return 0.0; }\n"
    # what's known of a title's middle: -1 when nothing is, or it's left over from another book
    funcs+=f"float middle(float n, float m) {{ if (n >= {ODD}.0 || mod(n, 37.0) < 0.5 || m < 0.5 || floor(m / {MORE*2}.0) != mod(n, 13.0) + 1.0) {{ return -1.0; }} return mod(m, {MORE*2}.0); }}\n"
    funcs+="float ownerOf(float n) { return mod(n, 16381.0) + 1.0; }\n"
    funcs+=f"float taken(float r, float n, float x) {{ return r > 1.5 || (r < 0.5 && x > 0.5 && floor(mod(x, {TAGS}.0) / 64.0) == ownerOf(n)) ? 1.0 : 0.0; }}\n"
    spot=[next(i for i,k in enumerate(KINDS) if k[0]==o) for o in ORDER]; assert sorted(spot)==list(range(K))
    funcs+="float kindAt(float p) { return "+" : ".join(f"p == {p}.0 ? {i}.0" for p,i in enumerate(spot))+" : 0.0; }\n"
    funcs+="float spotOf(float k) { return "+" : ".join(f"k == {i}.0 ? {p}.0" for p,i in enumerate(spot))+" : 0.0; }\n"
    for k,_,_,_ in KINDS: funcs+=f"string {k}Called(float x) {{ if (x < 0.5) {{ return \"The book's own\"; }} {chain('x',sorted(have[k].items()))}return \"\"; }}\n"
    alpha="abcdefghijklmnopqrstuvwxyz0123456789"
    funcs+="string letter(float x) { "+chain("x",[(i+1,c) for i,c in enumerate("abcdefghijklmnopqrstuvwxyz0123456789")])+"return \"\"; }\n"
    funcs+="string sort(float x) { "+chain("x",[(i,k[1]) for i,k in enumerate(KINDS)])+"return \"\"; }\n"
    funcs+="string andSort(float x) { "+chain("x",[(i,", "+k[1].lower()) for i,k in enumerate(KINDS)])+"return \"\"; }\n"
    funcs+="string others(float x) { "+chain("x",[(i," +"+str(i)) for i in range(1,K)])+"return \"\"; }\n"
    funcs+="float room4(float x) { return "+" : ".join(f"x == {i}.0 ? {k[2]}.0" for i,k in enumerate(KINDS))+" : 1.0; }\n"
    plain={k:extras_first.get(k,len(have[k])) for k,_,_,_ in KINDS}      # how many of each are ordinary
    of=lambda f: " : ".join(f"k == {i}.0 ? {f(k,n)}.0" for i,(k,_,n,_) in enumerate(KINDS))+" : 0.0"
    funcs+=f"float ordinary(float k) {{ return {of(lambda k,n:plain[k])}; }}\n"
    funcs+=f"float most(float k) {{ return {of(lambda k,n:len(have[k]))}; }}\n"
    # from the number that's kept to a design's place in the list, and back
    funcs+="float placeOf(float k, float x) { return x > ordinary(k) + 0.5 ? ordinary(k) + room4(k) - x : x; }\n"
    funcs+="float keptAs(float k, float x) { return x > ordinary(k) + 0.5 ? ordinary(k) + room4(k) - x : x; }\n"
    one("state float bookCount, bookIndex;",decl+"state float bookCount, bookIndex;")
    sync=" ".join(f"keptR[{i}] = room{i} < {ALL*IDS}.0 ? room{i} : 0.0; keptT[{i}] = name{i}; keptM[{i}] = more{i}; keptX[{i}] = trim{i} < {TOP//2}.0 ? trim{i} : 0.0;" for i in range(N))
    apply=" ".join(f"if (d[{i}] > 0.5) {{ {v} = "+(f"d[{i}] - 1.0" if plain[k]==len(have[k]) else f"d[{i}] > {plain[k]}.5 ? {plain[k]+n-1}.0 - d[{i}] : d[{i}] - 1.0")+"; }" for i,(k,_,n,v) in enumerate(KINDS) if v and len(have[k])>1)
    unpack=" ".join(f"q = floor(r / {n}.0); d[{i}] = r - q * {n}.0; r = q;" for i,(_,_,n,_) in reversed(list(enumerate(MAIN))))
    pack=" ".join(f"v = v * {n}.0 + d[{i}];" for i,(_,_,n,_) in enumerate(MAIN))
    packX=" ".join(f"v = v * {n}.0 + d[{FIRST+i}];" for i,(_,_,n,_) in reversed(list(enumerate(TRIMS))))      # the first kind lowest, so there can be more
    trimsTo=lambda a,s: f"r = floor(keptX[{s}] / {TAGS}.0); "+" ".join(f"q = floor(r / {n}.0); {a}[{FIRST+i}] = r - q * {n}.0; r = q;" for i,(_,_,n,_) in enumerate(TRIMS))
    zero=lambda a: f"for (int i = 0; i < {K}; i++) {{ "+a+"[i] = 0.0; }"
    copy=lambda a,b: f"for (int i = 0; i < {K}; i++) {{ "+a+"[i] = "+b+"[i]; }"
    put=lambda what: " ".join(f"if (w == {i}.0) {{ {c} = wv; }}" for i,c in enumerate(cells if what=="room" else [f"{what}{i}" for i in range(N)]))
    LAMP,TONE=(next(i for i,k in enumerate(KINDS) if k[0]==x) for x in ("glass","tone"))
    funcs+=f"float lampOf(float own) {{ return d[{LAMP}] > 0.5 ? placeOf({LAMP}.0, d[{LAMP}]) - 1.0 : own; }}\n"      # which lamp it is, with what's been chosen
    themed=f"lampOf(glassN) > {plain['glass']}.0 - 0.5"
    CHEESE=next(i for i,k in enumerate(KINDS) if k[0]=="cheese")
    one("void main() {",funcs+"\nvoid main() {")
    main=f"""    if (turnedOver > 0.5) {{ slot = slotWas - 1.0; going = goingWas - 1.0; primed = primedWas - 1.0; namedAt = namedWas - 1.0; turnedOver = 0.0; }}
    // The room the listener's made for this book, if they have.
    if (newBook || begun < 0.5) {{      // (the first book of all isn't a change)
        begun = 1.0;
        // Ten letters of its name: all of a short one, or the first five and the last five.
        string al = track.album.lower(); int from = al.starts("the ") ? 4 : 0; int n = 0; bool gapped = true; float plain = 0.0;
        for (int i = 0; i < 200; i++) {{
            int c = al.code(i + from); if (c < 0 || n > 78) break;
            float v = c > 96 && c < 123 ? float(c) - 96.0 : (c > 47 && c < 58 ? float(c) - 21.0 : 0.0);
            if (v > 0.5) {{ tl[n] = v; n = n + 1; gapped = false; plain += 1.0; }} else if (!gapped && c != 39 && c != 8217) {{ tl[n] = 0.0; n = n + 1; gapped = true; }}
        }}
        if (gapped && n > 0) {{ n = n - 1; }}
        float h1 = track.album.lower().hash(); float h2 = track.album.upper().hash();
        nameN = 0.0;
        for (int i = 0; i < 10; i++) {{ int j = n <= 10 || i < 5 ? i : n - 10 + i; nameN = nameN * 37.0 + (j < n ? tl[j] : 0.0); }}
        if (plain < 1.5) {{ nameN = {ODD}.0 + floor(fract(h1 * 4099.0 + h2 * 7919.0) * 4000000000000000.0); }}      // no letters of ours: a number stands for it
        idN = floor(fract(h1 * 4099.0 + h2 * 7919.0) * {IDS-1}.0) + 1.0;
        // Nine from the middle, 37 for a space; a shorter middle has noughts before it. {MORE}: there was more than that.
        moreN = 0.0; int mid = n > 19 ? 9 : n - 10;
        for (int i = 0; i < 9; i++) {{ int j = 5 + i - (9 - mid); moreN = moreN * 38.0 + (j < 5 ? 0.0 : (tl[j] < 0.5 ? 37.0 : tl[j])); }}
        moreN += (n > 19 ? {MORE}.0 : 0.0) + (mod(nameN, 13.0) + 1.0) * {MORE*2}.0; letters = plain < 1.5 ? 0.0 : float(n);
        view = 0.0; looks = 0.0; moreAt = -1.0; partly = 0.0; slot = -1.0; {zero('d')} {zero('kept8')}
    }}
    float mine = idN + 64.0 * ownerOf(nameN);
    float wantR = -1.0; float wantV = 0.0;
    // A tap that's just kept or cleared a room.
    if (primed > -0.5 && roomAt(primed) == aimRoom) {{
        bool trims = primed > {N}.0 - 0.5; int s = int(trims ? primed - {N}.0 : primed); if (trims) {{ keptX[s] = aimRoom; }} else {{ keptR[s] = aimRoom; }} primed = -1.0; sure = 0.0;
        used = 0.0; for (int i = 0; i < {N}; i++) {{ used += taken(keptR[i], keptT[i], keptX[i]); }}
        if (view > 1.5) {{ if (slot == going) {{ {zero('kept8')} {zero('d')} }} if (slot < -0.5) {{ slot = going; {zero('kept8')} view = 3.0; }} }}
        else if (trims) {{ for (int i = {FIRST}; i < {K}; i++) {{ kept8[i] = d[i]; }} partly = 0.0; }}
        else {{
            for (int i = 0; i < {FIRST}; i++) {{ kept8[i] = d[i]; }}
            for (int i = {FIRST}; i < {K}; i++) {{ kept8[i] = 0.0; }}
            if (aimRoom > 1.5 && mod(keptX[s], {TAGS}.0) == mine) {{ {trimsTo('kept8','s')} }}      // even those of a room this book had and cleared
            partly = 1.0;
        }}
    }}
    canDeco = track.album.length > 0 ? 1.0 : 0.0;
    // The keys. (9: to the kept rooms, 6 and 7 through them, 20 on to clear one; 8 and 10: out.)
    if (cmd > 0.5) {{
    if (cmd == 1.0) {{ view = 1.0; }}
    if (cmd == 2.0 || cmd == 3.0) {{ float by = cmd == 2.0 ? -1.0 : 1.0; for (int i = 0; i < 6; i++) {{ kindN = kindAt(mod(spotOf(kindN) + by + {K}.0, {K}.0)); if (kindN == {TONE}.0 ? {themed} : kindN == {CHEESE}.0 ? pets > 0.5 && treatN == 0.0 : (kindN < 4.5 || kindN > 8.5 || (kindN > 7.5 ? {"critters > 0.5" if len(have["moth"])>1 else "false"} : pets > 0.5))) break; }} }}
    if (cmd == 4.0 || cmd == 5.0) {{
        float by = cmd == 4.0 ? -1.0 : 1.0; float many = most(kindN) + 1.0; int k = int(kindN);
        d[k] = keptAs(kindN, mod(placeOf(kindN, d[k]) + by + many, many));
        if (kindN == {LAMP}.0 && !({themed})) {{ d[{TONE}] = 0.0; }}      // an ordinary lamp has only the one way to be
    }}
    if (cmd == 6.0) {{ page -= 1.0; }}
    if (cmd == 7.0) {{ page += 1.0; }}
    if (cmd == 8.0) {{ view = 0.0; looks = 0.0; sure = 0.0; }}
    if (cmd == 9.0) {{ view = 2.0; page = 0.0; sure = 0.0; drawn = -1.0; }}
    if (cmd == 10.0 && view > 1.5) {{ if (sure > 0.5) {{ sure = 0.0; }} else {{ view = 1.0; }} }}
    if (cmd == 11.0) {{ {zero('d')} }}
    if (cmd > 19.5) {{ int q = int(cmd - 20.0); going = rowAt[q]; sure = 1.0; for (int i = 0; i < 20; i++) {{ ch[{ROWS*20} + i] = ch[q * 20 + i]; }} }}
    cmd = 0.0;
    }}
    if (kindN == {TONE}.0 && !({themed})) {{ kindN = {LAMP}.0; }}
    if ((view < 0.5 || looks < 0.5) && primed < -0.5 && looks < 60.0) {{      // for the first second or two, in case what's kept is slow to arrive; and once at least, if Decorate's tapped as the book changes
        looks += 1.0; {sync}
        slot = -1.0; used = 0.0; float free = -1.0; r = 0.0;
        for (int i = 0; i < {N}; i++) {{
            if (taken(keptR[i], keptT[i], keptX[i]) > 0.5) {{ used += 1.0; if (keptT[i] == nameN && (keptR[i] > 1.5 ? floor(keptR[i] / {ALL}.0) == idN : mod(keptX[i], 64.0) == idN)) {{ slot = float(i); r = keptR[i] > 1.5 ? keptR[i] - idN * {ALL}.0 : 0.0; }} }}
            else if (free < -0.5) {{ free = float(i); }}
        }}
        {unpack}
        for (int i = {FIRST}; i < {K}; i++) {{ d[i] = 0.0; }}
        if (slot > -0.5 && mod(keptX[int(slot)], {TAGS}.0) == mine) {{ {trimsTo('d','int(slot)')} }}
        {copy('kept8','d')}
        if (slot < -0.5) {{ slot = free; }}
    }}
    // The key that opens Decorate, or comes back to it, keeps the book's name on the way, if there's room for it.
    commitName = -1.0;
    if (slot > -0.5 && canDeco > 0.5 && (view < 0.5 || view > 2.5)) {{
        float has = titleAt(slot);
        if (has == nameN) {{ if (namedAt == slot && namedFor == nameN) {{ view = 1.0; sure = 0.0; }} namedAt = -1.0; }}
        else {{
            if (has != nameN - 1.0) {{ float w = slot; float wv = nameN - 1.0; {put('name')} }}
            namedAt = slot; namedFor = nameN; commitName = slot;
        }}
    }} else {{ namedAt = -1.0; }}
    commitMore = -1.0; pri = 0.0;
    if (view > 0.5) {{
        bool keeps = false; bool differs = false; bool any = false; bool roomToo = false;
        for (int i = 0; i < {K}; i++) {{ if (kept8[i] > 0.5) {{ keeps = true; }} if (d[i] != kept8[i]) {{ differs = true; if (i < {FIRST}) {{ roomToo = true; }} }} if (d[i] > 0.5) {{ any = true; }} }}
        if (!differs) {{ partly = 0.0; }}
        priText = "Done";
        if (view < 1.5) {{
            if (differs && slot < -0.5) {{ pri = 3.0; priText = "Full: clear one"; }}
            else if (differs) {{
                pri = 2.0; priText = partly > 0.5 && !roomToo ? "Keep the rest" : "Keep"; int s = int(slot);
                if (!any) {{ wantR = slot; wantV = keptX[s] > 0.5 ? 1.0 : 0.0; }}
                else if (roomToo || (keptR[s] > 0.5 && keptR[s] < 1.5)) {{ wantR = slot; v = idN; {pack} wantV = v; }}
                else {{ wantR = slot + {N}.0; v = 0.0; {packX} wantV = v * {TAGS}.0 + mine; }}
            }}
            else if (keeps && letters > 9.5) {{      // the rest of its title goes with the Done
                float has = middleAt(slot);
                if (has == moreN) {{ keptM[int(slot)] = moreN; if (moreAt == slot) {{ view = 0.0; looks = 0.0; }} moreAt = -1.0; }}
                else {{ if (has != moreN - 1.0) {{ float w = slot; float wv = moreN - 1.0; {put('more')} }} moreAt = slot; commitMore = slot; }}
            }}
            float x = placeOf(kindN, d[int(kindN)]);
            {" ".join(f'if (kindN == {i}.0) {{ kindName = "{label}"; designName = {k}Called(x); }}' for i,(k,label,_,_) in enumerate(KINDS))}
        }} else if (view < 2.5) {{
            // The list: as many to a page as there's height for.
            rowsN = clamp(floor((height - 190.0) / 54.0), 1.0, {ROWS}.0); page = clamp(page, 0.0, max(0.0, ceil(used / rowsN) - 1.0)); listFrom = page * rowsN;
            float now = listFrom + used * 1000.0 + rowsN * 1000000.0;
            if (now != drawn) {{
                drawn = now; float c = 0.0;
                for (int i = 0; i < {ROWS}; i++) {{ rowAt[i] = -1.0; }}
                for (int i = 0; i < {N}; i++) {{
                    if (taken(keptR[i], keptT[i], keptX[i]) > 0.5) {{ float at = c - listFrom; c += 1.0; rowAt[int(at > -0.5 && at < rowsN ? at : {ROWS}.0)] = float(i); }}      // (the last place is for the rest)
                }}
                {" ".join(f"rs{i} = rowAt[{i}];" for i in range(ROWS))}
                for (int k = 0; k < {ROWS}; k++) {{
                    if (rowAt[k] > -0.5) {{
                        int s = int(rowAt[k]); float nm = keptT[s]; float mo = middle(nm, keptM[s]);
                        // Its title: five letters, nine from the middle if they're known, dots if there's more, and five from the end.
                        r = nm; for (int i = 0; i < 10; i++) {{ q = floor(r / 37.0); dg[i < 5 ? 19 - i : 9 - i] = r - q * 37.0; r = q; }}
                        r = mo > -0.5 ? mod(mo, {MORE}.0) : 0.0; for (int i = 0; i < 9; i++) {{ q = floor(r / 38.0); dg[13 - i] = r - q * 38.0; r = q; }}
                        bool dots = mo > -0.5 ? mo >= {MORE}.0 : mod(nm, 37.0) > 0.5; bool first = true;
                        for (int i = 0; i < 20; i++) {{
                            float x = i == 14 ? 0.0 : dg[i]; int o = k * 20 + i;
                            if (nm >= {ODD}.0) {{ ch[o] = i == 0 ? "A book" : ""; }}
                            else if (i == 14) {{ ch[o] = dots ? "\u2026" : ""; if (dots) {{ first = false; }} }}
                            else if (x > 0.5 && x < 36.5) {{ string l = letter(x); ch[o] = first ? l.upper() : l; first = false; }}
                            else if (x < 0.5 && i > 4 && i < 14) {{ ch[o] = ""; }}
                            else {{ ch[o] = " "; first = true; }}
                        }}
                        // What's been chosen for it.
                        r = keptR[s] > 1.5 ? keptR[s] : 0.0; for (int i = 0; i < {FIRST}; i++) {{ float n = room4(float({FIRST-1} - i)); q = floor(r / n); dg[{FIRST-1} - i] = r - q * n; r = q; }}
                        for (int i = {FIRST}; i < {K}; i++) {{ dg[i] = 0.0; }}
                        if (floor(mod(keptX[s], {TAGS}.0) / 64.0) == ownerOf(nm)) {{ {trimsTo("dg","s")} }}
                        // The first few by name, and how many more; or one more name, if that's all there is.
                        float all = 0.0; float said = 0.0; for (int i = 0; i < {K}; i++) {{ if (dg[i] > 0.5) {{ all += 1.0; }} }}
                        for (int i = 0; i < {SAID}; i++) {{ bit[k * {SAID} + i] = ""; }}
                        for (int i = 0; i < {K}; i++) {{ if (dg[i] > 0.5) {{
                            if (said < {SAID-1}.0 || all == {SAID}.0) {{ bit[k * {SAID} + int(said)] = said < 0.5 ? sort(float(i)) : andSort(float(i)); }}
                            said += 1.0;
                        }} }}
                        if (all > {SAID}.0) {{ bit[k * {SAID} + {SAID-1}] = others(all - {SAID-1}.0); }}
                    }}
                }}
            }}
            if (sure > 0.5) {{ pri = 5.0; priText = "Yes, clear it"; wantR = going; wantV = keptX[int(going)] > 0.5 ? 1.0 : 0.0; }}
        }} else {{ pri = 6.0; }}
    }} else {{ moreAt = -1.0; }}
    // One room at a time is put ready for a tap, and put back as it was if the tap never comes.
    commitRoom = -1.0;
    if (primed > -0.5 && primed != wantR) {{ float w = primed; float wv = primed > {N}.0 - 0.5 ? keptX[int(primed - {N}.0)] : keptR[int(primed)]; {put('room')} primed = -1.0; }}
    else if (wantR > -0.5) {{
        if (primed < -0.5 || aimRoom != wantV || roomAt(wantR) != (wantV > 0.5 ? wantV - 1.0 : {TOP-1}.0)) {{ float w = wantR; float wv = wantV > 0.5 ? wantV - 1.0 : {TOP-1}.0; {put('room')} }}
        primed = wantR; aimRoom = wantV; commitRoom = wantR;
    }}
    slotWas = slot + 1.0; goingWas = going + 1.0; primedWas = primed + 1.0; namedWas = namedAt + 1.0;
    leafN = leaf;
    // A themed lamp that's been chosen has its signature colours, unless it's to match the room.
    ownGlass = {themed} ? (d[{TONE}] > 0.5 ? d[{TONE}] - 1.0 : (d[{LAMP}] > 0.5 ? 1.0 : ownGlass)) : 0.0;
    {apply}
    wallTint = d[1];
    showMouse = view > 0.5 && view < 1.5 && ((kindN > 5.5 && kindN < 7.5) || kindN == {CHEESE}.0) ? 1.0 : 0.0;
"""
    main="    float r = 0.0; float q = 0.0; float v = 0.0;\n"+main
    m=re.search(r"\n    if \(paperN < 0\.5\) \{ sheetW",program); assert m; program=program[:m.start()+1]+main+program[m.start()+1:]
    m1=next(i for i,k in enumerate(KINDS) if k[0]=="metal"); one("    metal = metalN < 0.5 ?",f"    if (d[{m1}] > 0.5) {{ metalN = d[{m1}] - 1.0; }}\n    metal = metalN < 0.5 ?")
    one("    // The metal is one that suits the wall","    if (wallTint > 0.5) { "+" ".join(f"if (wallTint == {i+1}.0) {{ wallT = {c}; }}" for i,(_,c) in enumerate(COLOURS))+" }\n    // The metal is one that suits the wall")
    one("grey > 0.5 && wallpaint < 0.5 ?","grey > 0.5 && wallpaint < 0.5 && wallTint < 0.5 ?")
    one("    mouseOut = skin.ease(still","    if (showMouse > 0.5 && pets > 0.5 && lampOff < 0.5) { still = 3.0; }\n    mouseOut = skin.ease(still")
    keys={"decoKey":1,"kindL":2,"kindR":3,"designL":4,"designR":5,"keptL":6,"keptR_":7,"shutKey":8,"roomsKey":9,"backKey":10,"noKey":10,"ownKey":11}
    one('void onTap(Tap t) { if (motion',"void onTap(Tap t) { "+" ".join(f"if (t.node == nodes.{k}) {{ cmd = {v}.0; }}" for k,v in keys.items())+" "+" ".join(f"if (t.node == nodes.row{i}) {{ cmd = {20+i}.0; }}" for i in range(ROWS))+''' if (t.node == nodes.priKey) { cmd = pri == 3.0 ? 9.0 : (pri < 0.5 && commitMore < -0.5 ? 8.0 : 0.0); }
    if (cmd > 0.5) { skin.haptic("tick"); } else if (view < 0.5 && motion''')
    # the room's own shader greys a grey cover's paper unless the wall's been painted
    room=next(n for n in root["children"] if n.get("shader")=="room"); u=room["uniforms"]; assert u["grey"]=="=wallpaint > 0.5 ? 0.0 : grey"; u["grey"]="=wallpaint > 0.5 || wallTint > 0.5 ? 0.0 : grey"

    center={"alignItems":"center","justifyContent":"center"}
    def tap(name,label,child,w=44,h=44,**k): return {"type":"box","role":"button","as":name,"label":label,"style":{"width":w,"height":h,**center,**k.pop("style",{})},"children":child if isinstance(child,list) else [child],**k}
    icon=lambda n,size,color="=quiet": {"type":"icon","icon":n,"color":color,"style":{"width":size,"height":size},"hovered":{"color":"=accent"}}
    words=lambda t,size=14,color="=ink",**k: {"type":"text","text":t,"size":size,"lineHeight":20 if size<18 else 26,"lines":1,"align":"center","color":color}|k
    def pill(name,label,text,when=None,strong=False,**k):
        n=tap(name,label,[{"type":"box","fill":"=accent" if strong else "=skin.alpha(ink, 0.10)","radius":17,"style":{**FILL,"top":5,"bottom":5}},words(text,14,"=skin.lum(accent) > 0.45 ? #1b1410 : #f6eedf" if strong else "=ink")],None,44,**k)
        n["style"].pop("width"); n["style"]["paddingHorizontal"]=14
        if when: n["when"]=when
        return n
    # A key laid over another, which keeps something: only the one for the slot in hand is there. In twenties, so few are looked at.
    def commit(names_,at,label): return {"type":"box","when":f"=({at}) > -0.5","style":FILL,"children":[{"type":"box","when":f"=({at}) >= {g}.0 && ({at}) < {g+20}.0","style":FILL,"children":[
        {"type":"button","action":f"cycle:{names_[i]}={TOP}","label":label,"haptic":"tap","when":f"=({at}) == {i}.0","style":FILL} for i in range(g,min(len(names_),g+20))]} for g in range(0,len(names_),20)]}
    primary=pill("priKey","Keep or finish","{=priText}","=pri < 5.5",strong=True); primary["children"]+=[commit(cells,"commitRoom","Keep"),commit([f"more{i}" for i in range(N)],"commitMore","Done")]
    carry=pill("carryKey","Carry on decorating","Carry on","=view > 2.5",strong=True); carry["children"].append(commit([f"name{i}" for i in range(N)],"commitName","Carry on decorating"))
    def line(l,r,middle,what): return {"type":"box","style":{"flexDirection":"row","alignItems":"center","width":"100%","maxWidth":348,"height":42},"landscape":{"style":{"width":"auto","flex":1,"minWidth":0,"maxWidth":300}},"children":[
        tap(l,"Previous "+what,icon("chevron-left",18)),{"type":"box","style":{"flex":1,"minWidth":0},"children":middle},tap(r,"Next "+what,icon("chevron-right",18))]}
    def title(k,**s): return {"type":"text","text":"".join(f"{{=ch[{k*20+i}]}}" for i in range(20)),"lines":1,"color":"=ink","font":"serif","fallback":"serif",**s}
    def listed(i): return {"type":"box","when":f"=rs{i} > -0.5","style":{"flexDirection":"row","alignItems":"center","height":54,"width":"100%"},"children":[
        {"type":"box","style":{"flex":1,"minWidth":0},"children":[title(i,size=17,lineHeight=23),words("".join(f"{{=bit[{i*SAID+j}]}}" for j in range(SAID)),12,"=quiet",align="left",lineHeight=17)]},
        words("This book",12,"=accent",when=f"=rs{i} == slot",style={"marginLeft":8}),
        pill(f"row{i}","Clear this book's room","Clear",style={"marginLeft":8})]}
    row={"flexDirection":"row","flexWrap":"wrap","alignItems":"center","justifyContent":"center","columnGap":8}
    panel={"type":"box","role":"button","as":"decoPanel","label":"Decorating","cursor":"default","when":"=view > 0.5","fill":"#1a110c","style":{**FILL,**center,"paddingHorizontal":12},"children":[
        {"type":"box","when":"=view < 1.5","style":{"width":"100%","alignItems":"center"},"children":[
            {"type":"box","style":{"width":"100%","alignItems":"center"},"landscape":{"style":{"flexDirection":"row","justifyContent":"center","gap":16}},"children":[
                line("kindL","kindR",[words("{=kindName}",14,"=quiet")],"thing to change"),
                line("designL","designR",[words("{=designName}",18,font="serif",fallback="serif")],"design")]},
            {"type":"box","style":{**row,"marginTop":6},"children":[
                pill("shutKey","Close without keeping","Cancel","=pri == 2.0 || pri == 3.0"),
                pill("ownKey","Back to the book's own room","Reset"),
                pill("roomsKey","Rooms you've kept","Rooms {=used}/"+str(N)),
                pill("noKey","Leave it as it is","Leave it","=view > 1.5 && view < 2.5"),
                carry,
                primary]}]},
        {"type":"box","when":"=view > 1.5 && view < 2.5 && sure > 0.5","style":{"width":"100%","alignItems":"center"},"children":[words("Clear this book's room?",14,"=quiet"),title(ROWS,size=20,lineHeight=28,align="center"),{"type":"box","style":{"height":6}}]},
        {"type":"box","when":"=view > 2.5","style":{"width":"100%","alignItems":"center"},"children":[words("Cleared. There's a place for this book now.",14,"=quiet")]}]}
    last=panel["children"][0]["children"].pop(); ks=last["children"]; ks[1]["when"]="=view < 1.5"; ks[2]["when"]="=view < 1.5"; panel["children"].append(last)
    # The kept rooms, over everything.
    rooms_={"type":"box","role":"button","as":"roomsPanel","label":"Rooms you've kept","cursor":"default","when":"=view > 1.5 && view < 2.5 && sure < 0.5","fill":"#1a110c","style":FILL,"children":[
        {"type":"box","safe":"both","style":{"flex":1,"alignItems":"center","paddingHorizontal":24,"paddingTop":28,"paddingBottom":14},"children":[{"type":"box","style":{"flex":1,"width":"100%","maxWidth":520},"children":[
            words("Decorated books",22,font="serif",fallback="serif",align="left"),
            words("{=used} of "+str(N)+" places used",13,"=quiet",align="left",style={"marginBottom":10}),
            *[listed(i) for i in range(ROWS)],
            {"type":"box","style":{"flex":1}},
            {"type":"box","style":{"flexDirection":"row","alignItems":"center","height":44},"children":[
                pill("backKey","Back to decorating","Back",strong=True),{"type":"box","style":{"flex":1}},
                tap("keptL","Earlier books",icon("chevron-left",18),when="=listFrom > 0.5"),
                words("{=listFrom + 1.0} to {=min(used, listFrom + rowsN)}",13,"=quiet",when="=used > rowsN"),
                tap("keptR_","Later books",icon("chevron-right",18),when="=listFrom + rowsN < used")]}]}]}]}
    root["children"].append(rooms_)
    # the panel's colour goes on past the screen's margins (a camera's, a home bar's), but not over a contents page beside it
    panel["children"][:0]=[{"type":"box","when":w,"fill":"#1a110c","style":{"position":"absolute","top":0,"bottom":-80,"left":-120,"right":r}} for w,r in (("=beside",0),("=!beside",-120))]
    bottom=next(n for n in root["children"][1]["children"] if n["type"]=="box" and "paddingHorizontal" in n.get("style",{})); bottom["children"].append(panel)
    deco=tap("decoKey","Decorate this book's room",[icon("magic",18),commit([f"name{i}" for i in range(N)],"view < 0.5 ? commitName : -1.0","Decorate this book's room")],when="=!tv && canDeco > 0.5")
    parts["outputs"]["children"].insert(1,deco)
    # Plexamp gives a touch to the page bar or the volume before whatever's drawn over them, so while they're covered they aren't there.
    # (The book's pages are drawn by something else, and stay.)
    def clear(n):
        if isinstance(n,list): [clear(c) for c in n]
        elif isinstance(n,dict):
            if n.get("type") in ("seek","volume"):
                assert "when" not in n; kind={**n}; size=n["style"]; n.clear()
                n.update({"type":"box","style":size,"children":[{**kind,"when":"=view < 0.5","style":FILL}]})
            else: [clear(c) for c in n.values()]
    clear(parts); clear(root)
    return program
