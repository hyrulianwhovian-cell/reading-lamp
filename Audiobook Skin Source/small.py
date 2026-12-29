"""Packs code tight for the skin: no comments, and no spaces that don't matter."""
import re
def small(t):
    out=[]
    for i,s in enumerate(re.split(r'("(?:[^"\\\n]|\\.)*")',re.sub(r'(?m)^((?:[^"\n/]|"[^"\n]*"|/(?!/))*)//[^\n]*',r'\1',t))):
        if i%2==0:
            s=re.sub(r'\s+',' ',s); s=re.sub(r' ?([*/%=<>!&|?:;,(){}\[\]]) ?',r'\1',s)
            s=re.sub(r'(?<![-+]) ?([-+]) ?(?![-+ ])',r'\1',s)      # never two signs run together
        out.append(s)
    return "".join(out).strip()+"\n"
