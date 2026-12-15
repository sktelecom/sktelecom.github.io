"""SBOM 생성 방법 페이지의 도구 선택 다이어그램(SVG)을 국문과 영문으로 생성한다.

문구나 배치를 고칠 때는 SVG를 직접 고치지 말고 이 스크립트를 고친 뒤 다시 생성한다.
생성한 SVG는 페이지에서 {{< inline-svg "tool-selection.svg" >}} 단축코드로 넣는다.

사용:
  python3 scripts/gen-tool-selection-svg.py ko content/ko/guide/supply-chain/for-suppliers/creation-guide/tool-selection.svg
  python3 scripts/gen-tool-selection-svg.py en content/en/guide/supply-chain/for-suppliers/creation-guide/tool-selection.svg
"""
import sys, html
T = {
 "ko": dict(
  title="OS 포함 여부에 따른 SBOM 스캔 도구 선택",
  start="공급 소프트웨어 분류",
  g1="OS 미포함 공급", g2="OS(예: Linux) 포함 공급",
  c1=[("소스코드·앱",["(예: OSS/BSS, 관리 포털, 미들웨어)"]),
      ("실행 파일·라이브러리",["(예: .jar, .dll, .so)"]),
      ("범용 OS 없는 펌웨어",["(예: 베어메탈·RTOS 단말)"])],
  c2=[("컨테이너 이미지",["(예: CNF, 컨테이너형 네트워크 기능)"]),
      ("서버·VM 이미지",["(예: VNF, 서버 어플라이언스)"]),
      ("OS 내장 펌웨어",["(예: 기지국, 라우터, OLT/ONT, 셋톱박스)"])],
  s1="소스코드 스캔", s1none="OS 층 없음",
  s2="소스코드 + OS 이미지 스캔",
  s2a=("OS (예: Linux) 스캔",["BomLens 또는 Syft·Trivy","(OS 내장 펌웨어는 BomLens)"]),
  s2b=("소스코드 스캔",["BomLens 또는 cdxgen"]),
  end="SBOM 제출"),
 "en": dict(
  title="Choosing SBOM scan tools by whether the delivery includes an OS",
  start="Classify the supplied software",
  g1="Delivery without an OS", g2="Delivery including an OS (e.g., Linux)",
  c1=[("Source code / app",["(e.g., OSS/BSS, portals, middleware)"]),
      ("Executable / library",["(e.g., .jar, .dll, .so)"]),
      ("Firmware without a general-purpose OS",["(e.g., bare-metal / RTOS devices)"])],
  c2=[("Container image",["(e.g., CNF, containerized network function)"]),
      ("Server / VM image",["(e.g., VNF, server appliance)"]),
      ("Firmware with an embedded OS",["(e.g., base stations, routers,","OLT/ONT, set-top boxes)"])],
  s1="Scan the source code", s1none="No OS layer",
  s2="Scan source + OS image",
  s2a=("OS (e.g., Linux) scan",["BomLens or Syft/Trivy;","BomLens for firmware with an embedded OS"]),
  s2b=("Source code scan",["BomLens or cdxgen"]),
  end="Submit the SBOM"),
}
GREEN=dict(bg="#F1FAF5", st="#00A651", tx="#0A5A32", bg2="#D9F0E4")
PURP=dict(bg="#FAF4FB", st="#68127A", tx="#4A0D57", bg2="#EEDCF3")
e=html.escape
def text(x,y,s,size=15,weight=400,fill="#171717",anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{e(s)}</text>'
def card(x,y,w,h,title,lines,stroke="#c8c8c8"):
    out=[f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#ffffff" stroke="{stroke}" stroke-width="1"/>']
    n=1+len(lines); lh=21; top=y+h/2-(n-1)*lh/2+5
    out.append(text(x+w/2,top,title,15,600))
    for i,l in enumerate(lines):
        out.append(text(x+w/2,top+lh*(i+1),l,13.5,400,"#525252"))
    return out
def gen(lang):
    t=T[lang]; o=[]
    W=860
    A='style="stroke:var(--skt-text-muted,#737373)" fill="none" stroke-width="1.5"'
    # start
    o+= [f'<rect x="300" y="8" width="260" height="40" rx="20" fill="#F2F2F2" stroke="#171717" stroke-width="1.5"/>', text(430,33,t["start"],15,600)]
    o.append(f'<path d="M430 48 V66 H220 V84" {A} marker-end="url(#ah-{lang})"/>')
    o.append(f'<path d="M430 66 H640 V84" {A} marker-end="url(#ah-{lang})"/>')
    # groups
    gy,gh=88,330
    for gx,lab,cards,c in ((20,t["g1"],t["c1"],GREEN),(440,t["g2"],t["c2"],PURP)):
        o.append(f'<rect x="{gx}" y="{gy}" width="400" height="{gh}" rx="8" fill="{c["bg"]}" stroke="{c["st"]}" stroke-width="1"/>')
        o.append(text(gx+200,gy+28,lab,15,700,c["tx"]))
        for i,(ti,li) in enumerate(cards):
            o+=card(gx+20,gy+44+i*94,360,84,ti,li)
    # arrows to scan
    sy=gy+gh
    o.append(f'<path d="M220 {sy} V{sy+30}" {A} marker-end="url(#ah-{lang})"/>')
    o.append(f'<path d="M640 {sy} V{sy+30}" {A} marker-end="url(#ah-{lang})"/>')
    s0=sy+34; sh=232
    o.append(f'<rect x="20" y="{s0}" width="400" height="{sh}" rx="8" fill="{GREEN["bg2"]}" stroke="{GREEN["st"]}" stroke-width="1"/>')
    o.append(text(220,s0+28,t["s1"],15,700,GREEN["tx"]))
    o.append(f'<rect x="40" y="{s0+44}" width="360" height="84" rx="6" fill="none" stroke="{GREEN["st"]}" stroke-width="1" stroke-dasharray="5 4"/>')
    o.append(text(220,s0+44+47,t["s1none"],13.5,400,"#525252"))
    o+=card(40,s0+44+94,360,84,t["s2b"][0],t["s2b"][1],GREEN["st"])
    o.append(f'<rect x="440" y="{s0}" width="400" height="{sh}" rx="8" fill="{PURP["bg2"]}" stroke="{PURP["st"]}" stroke-width="1"/>')
    o.append(text(640,s0+28,t["s2"],15,700,PURP["tx"]))
    o+=card(460,s0+44,360,84,t["s2a"][0],t["s2a"][1],PURP["st"])
    o+=card(460,s0+44+94,360,84,t["s2b"][0],t["s2b"][1],PURP["st"])
    # merge to submit
    b=s0+sh
    o.append(f'<path d="M220 {b} V{b+20} H640 V{b} M430 {b+20} V{b+38}" {A} marker-end="url(#ah-{lang})"/>')
    py=b+42
    o+= [f'<rect x="340" y="{py}" width="180" height="40" rx="20" fill="#F2F2F2" stroke="#171717" stroke-width="1.5"/>', text(430,py+25,t["end"],15,600)]
    H=py+48
    head=(f'<svg class="skt-diagram" viewBox="0 0 {W} {H}" width="100%" role="img" aria-labelledby="tsd-{lang}" '
          f'xmlns="http://www.w3.org/2000/svg" style="font-family:inherit;max-width:{W}px;display:block;margin:1rem auto">'
          f'<title id="tsd-{lang}">{e(t["title"])}</title>'
          f'<defs><marker id="ah-{lang}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
          f'<path d="M0 0 L10 5 L0 10 z" style="fill:var(--skt-text-muted,#737373)"/></marker></defs>')
    return head+"".join(o)+"</svg>\n"
lang,out=sys.argv[1],sys.argv[2]
open(out,"w").write(gen(lang))
