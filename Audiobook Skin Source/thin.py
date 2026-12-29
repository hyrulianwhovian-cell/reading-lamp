"""Leaves out of a drawing whatever the design it's for never uses, so that each design has a small file of its own.
The graphics card has to make ready whatever is in a file the first time it's drawn, used or not."""
import re
def close(t,i,a='{',b='}'):
    d=0
    for k in range(i,len(t)):
        if t[k]==a: d+=1
        elif t[k]==b:
            d-=1
            if d==0: return k
    raise ValueError
def decide(c,known,tests):
    """True, False or None (not known before it's drawn) for a condition."""
    for fn,var in tests.items(): c=re.sub(r'\b'+fn+r'\((\d+\.?\d*)\)',lambda m:str(abs(known[var]-float(m[1]))<0.5) if var in known else m[0],c)
    for var,v in known.items(): c=re.sub(r'\b'+var+r'\s*(<=|>=|<|>)\s*(\d+\.?\d*)(?![\w.]|\s*[-+*/])',lambda m:str(eval(f'{v}{m[1]}{m[2]}')),c)
    def go(s):
        s=s.strip()
        parts=[];d=0;last=0
        for op in ('||','&&'):
            parts=[];d=0;last=0
            for k in range(len(s)):
                d+=s[k]=='('; d-=s[k]==')'
                if d==0 and s[k:k+2]==op: parts.append(s[last:k]); last=k+2
            if parts:
                r=[go(x) for x in parts+[s[last:]]]
                if op=='||': return True if True in r else (False if all(x is False for x in r) else None)
                return False if False in r else (True if all(x is True for x in r) else None)
        if s.startswith('!'): x=go(s[1:]) if re.fullmatch(r'!\s*(\(.*\)|True|False)',s) else None; return None if x is None else not x
        if s.startswith('(') and close(s,0,'(',')')==len(s)-1: return go(s[1:-1])
        return {'True':True,'False':False}.get(s)
    return go(c)
def settle(t,known,tests):
    """The code with every `a ? b : c` that's already decided made the one it comes to."""
    i=0
    while (i:=t.find('?',i))>=0:
        a=i; d=0
        while True:      # back to where its condition starts
            c=t[a-1]
            if c in ')]': d+=1
            elif c in '([':
                if d==0: break
                d-=1
            elif d==0 and (c in ',;{}?:' or (c=='=' and t[a-2] not in '=<>!' and t[a]!='=')): break
            a-=1
        m=re.match(r'\s*return\b',t[a:i]); a+=m.end() if m else 0
        v=decide(t[a:i],known,tests)
        if v is None: i+=1; continue
        def on(k,stop):
            d=0; q=0
            while True:
                c=t[k]
                if d==0 and c==':' and q: q-=1
                elif d==0 and c in stop: return k
                elif d==0 and c=='?': q+=1
                elif c in '([': d+=1
                elif c in ')]': d-=1
                k+=1
        b=on(i+1,':'); e=on(b+1,'),;:]')
        t=t[:a]+' ('+t[i+1 if v else b+1:b if v else e].strip()+')'+t[e:]; i=a
    return t
KIND=r'(?:float|half|int|bool|float[234]|half[234]|float2x2)'
def unread(t):
    """The code without the values that are worked out and never read. On Android one of those, `float a = abs(x);`, can stop the whole
    drawing, and the rest of the screen with it (engine 0.35.16 puts it right, but not everyone has that)."""
    t=re.sub(r'//[^\n]*','',t)
    acts=[m[1] for m in re.finditer(r'^\w+ (\w+)\(([^)]*)\)\s*\{',t,re.M) if re.search(r'\b(?:out|inout)\b',m[2])]      # calls that matter for themselves
    decl=re.compile(r'(?<=[;{}\s])(?:const )?'+KIND+r' (?=\w+\s*[=,;])')
    while True:
        gone=False
        for f in re.finditer(r'^\w+ \w+\([^)]*\)\s*\{',t,re.M):
            s=f.end()-1; e=close(t,s)
            for m in decl.finditer(t,s,e):
                z=t.index(';',m.end())
                if t[:m.start()].rstrip().endswith('('): continue      # a loop's own
                parts=[]; d=0; cur=''
                for c in t[m.end():z]:
                    d+=c in '(['; d-=c in ')]'
                    if c==',' and d==0: parts.append(cur); cur=''
                    else: cur+=c
                parts.append(cur)
                keep=[p for p in parts if len(re.findall(r'(?<![\w.])'+re.match(r'\s*(\w+)',p)[1]+r'\b',t[s:e]))>1 or any(re.search(r'\b'+a+r'\s*\(',p) for a in acts)]
                if len(keep)<len(parts): t=t[:m.start()]+(m[0]+','.join(keep).strip()+';' if keep else '')+t[z+1:]; gone=True; break
            if gone: break
        if not gone: return spare(t)
def spare(t):
    """The code without the functions, constants and uniforms nothing asks for."""
    fn=re.compile(r'^(?:float[234]?|half4|bool|void) (\w+)\([^)]*\)\s*\{',re.M)
    while True:
        for m in fn.finditer(t):
            if m[1]!='main' and len(re.findall(r'\b'+m[1]+r'\b',t))==1: t=t[:m.start()]+t[close(t,m.end()-1)+1:]; break
        else: break
    t=re.sub(r'^(?:uniform|const) \w+ (\w+)(?: = [^;,]+)?;[ \t]*\n',lambda m:m[0] if len(re.findall(r'\b'+m[1]+r'\b',t))>1 else '',t,flags=re.M)
    return re.sub(r'\n\s*\n+','\n',re.sub(r'[ \t]+\n','\n',t)).strip()+'\n'
def thin(t,known,tests,also={}):
    """The code with what these values never reach left out."""
    t=re.sub(r'//[^\n]*','',t); i=0
    while (m:=re.compile(r'\bif\s*\(').search(t,i)):
        a=m.start(); p=close(t,m.end()-1,'(',')'); v=decide(t[m.end():p],{**known,**also},tests); b=t.index('{',p); assert not t[p+1:b].strip(),t[a:a+90]; e=close(t,b); el=re.compile(r'\s*else\s*').match(t,e+1)
        if v is None: i=b+1; continue
        if not el: t=t[:a]+(('{'+t[b+1:e]+'}') if v else '')+t[e+1:]; i=a; continue
        # the end of the whole of what follows `else`
        k=el.end()
        while True:
            if t[k]=='{': z=close(t,k); break
            q=t.index('(',k); y=close(t,t.index('{',close(t,q,'(',')'))); n=re.compile(r'\s*else\s*').match(t,y+1)
            if not n: z=y; break
            k=n.end()
        rest=t[el.end():z+1]; t=t[:a]+(t[b:e+1] if v else (rest if rest.startswith(('{','if')) else '{'+rest+'}'))+t[z+1:]; i=a
    for var,v in known.items(): t,n=re.subn(r'uniform float '+var+r';',f'const float {var} = {float(v)};',t); assert n==1,var
    return unread(settle(t,{**known,**also},tests))
