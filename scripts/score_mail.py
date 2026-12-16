#!/usr/bin/env python3
"""Mechanical lint for CircleFX outreach drafts. Supports SKILL.md rubric; never replaces reader judgement.
Usage: python3 score_mail.py draft.txt [--subject "..."] [--round 1|2|3|4|reply]
Exit 1 if hard-cap violation or mechanical score < 85."""
import argparse, re, sys
SPAM=["guaranteed","100% free","act now","urgent","click here","risk-free","limited time","buy now","free offer","best price","lowest price","winner","double your","no obligation","special promotion"]
AI_SLOP=["delve","elevate","seamless","game-changer","synergy","hope this email finds you well","unlock your potential","leverage","streamline","revolutionize","cutting-edge","tapestry","testament","paradigm","i hope this email finds you well","please do not hesitate","we would be honored","leading studio","competitive prices"]
HARD=[(r"free (test|shot|scene|breakdown|work)","free work offer"),(r"budget range you had in mind|what.*budget.*in mind","asking budget range"),(r"you know where to find us","condescending phrase"),(r"i (cannot|can't) promise","cannot-promise hedging"),(r"saw you (opened|clicked)|thanks for (opening|clicking|watching the showreel)","tracking knowledge"),(r"should i send you my showreel","showreel ask"),(r"1-scene test|one-scene test","test push"),(r"book a (call|meeting)|schedule a call|hop on a call","meeting push")]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("--subject",default=""); ap.add_argument("--round",default="1")
    a=ap.parse_args(); text=open(a.file,encoding="utf-8").read(); low=text.lower()
    words=re.findall(r"[A-Za-z']+",text); n=len(words); score=100; faults=[]; hard=[]
    if "\u2014" in text or "\u2013" in text: hard.append("em/en dash present")
    for pat,label in HARD:
        if re.search(pat,low): hard.append(label)
    if re.search(r"\[[A-Za-z][^\]]*\]|\{\{[^}]+\}\}|<[^>]+>",text): hard.append("leftover placeholder")
    # length bands by round
    lo,hi=(75,160) if a.round=="1" else (40,140) if a.round in("2","3","4") else (30,320)
    if n<lo: score-=min(16,(lo-n)//3+4); faults.append(f"short: {n} words (target {lo}-{hi})")
    if n>hi: score-=min(16,(n-hi)//8+4); faults.append(f"long: {n} words (target {lo}-{hi})")
    links=re.findall(r"https?://[^\s)>\"]+",text)
    if len(links)>1: score-=7*(len(links)-1); faults.append(f"{len(links)} links (max 1 in body)")
    if any(s in low for s in ["bit.ly","tinyurl","t.co/"]): score-=18; faults.append("link shortener")
    spam=[s for s in SPAM if s in low]
    if spam: score-=min(20,7*len(spam)); faults.append("spam phrases: "+", ".join(spam))
    slop=[s for s in AI_SLOP if s in low]
    if slop: score-=min(20,6*len(slop)); faults.append("AI-slop/corporate phrases: "+", ".join(slop))
    caps=[w for w in re.findall(r"\b[A-Z]{4,}\b",text) if w not in ("VFX","CGI","HQ","TVC","USD")]
    if caps: score-=min(15,5*len(caps)); faults.append("shouting caps: "+", ".join(caps[:5]))
    q=text.count("?")
    if q==0: score-=8; faults.append("no question / open ending")
    if q>2: score-=6*(q-2); faults.append(f"{q} questions (one open loop only)")
    you=len(re.findall(r"\b(you|your|yours)\b",low)); we=len(re.findall(r"\b(i|we|our|us|my)\b",low))
    if we>0 and you/max(we,1)<0.4: score-=5; faults.append(f"you/we ratio low ({you}/{we}), reader-first check")
    sents=[s for s in re.split(r"[.!?]+",text) if s.strip()]
    if sents and n/len(sents)>24: score-=6; faults.append("sentences long, readability")
    if a.subject:
        if len(a.subject)>60: score-=5; faults.append("subject long")
        if re.search(r"test",a.subject.lower()): hard.append("test offer in subject")
    if "warm regards" not in low and a.round!="reply": score-=5; faults.append("missing Warm regards")
    if hard: score=min(score,69)
    score=max(0,min(100,score))
    print(f"Mechanical score: {score}/100  words={n} links={len(links)} questions={q} you/we={you}/{we}")
    for h in hard: print("HARD CAP 69:",h)
    for f in faults: print("fault:",f)
    if not hard and not faults: print("no mechanical faults; still score by SKILL.md rubric as reader")
    print("VERDICT:", "PASS mechanical, rubric >=85 still required" if score>=85 and not hard else "REWRITE and re-score")
    sys.exit(0 if score>=85 and not hard else 1)
if __name__=="__main__": main()
