"""Private editable label hypothesis only; not a full reconstruction and not distributed."""
import argparse,json,xml.etree.ElementTree as ET,hashlib
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('run',type=Path);args=p.parse_args();d=json.loads((args.run/'recognition-private.json').read_text());ns='http://www.w3.org/2000/svg';ET.register_namespace('',ns);tag=lambda name:f'{{{ns}}}{name}'
 for mode,rp in d['replicas'].items():
  svg=ET.Element(tag('svg'),{'width':'5656','height':'723','viewBox':'0 0 5656 723','data-state':'REVIEW'});ET.SubElement(svg,tag('desc')).text='Private label-only adaptation of Wikimedia Engineering Process Flow.svg by ThoughtWorks, CC BY-SA 3.0, https://commons.wikimedia.org/wiki/File:Wikimedia_Engineering_Process_Flow.svg ; https://creativecommons.org/licenses/by-sa/3.0/. Native text candidate geometry/roles are approximate; no semantic topology. No redistribution.'
  g=ET.SubElement(svg,tag('g'),{'id':'review'});hold=ET.SubElement(svg,tag('g'),{'id':'hold','display':'none'});counts={'visible':0,'hidden':0}
  for r in rp['labels']:
   t=r['prediction']['en']['text'];q=r['quad'];x=min(x for x,y in q);y=min(y for x,y in q);right=max(x for x,y in q);bot=max(y for x,y in q)
   if not t:continue
   is_review=r['state']=='REVIEW_TEXT';parent=g if is_review else hold;counts['visible' if is_review else 'hidden']+=1
   # Candidate positions/font estimated purely from detected quad; no underlying source image.
   node=ET.SubElement(parent,tag('text'),{'id':f'label-{r["id"]}','x':str(round((x+right)/2,3)),'y':str(round((y+bot)/2,3)),'font-size':str(round(max(5,min((bot-y)*.65,(right-x)*1.6/max(1,len(t)))),3)),'font-family':'sans-serif','text-anchor':'middle','dominant-baseline':'middle','data-state':r['state']});node.text=t
  path=args.run/f'{mode}-private-editable.svg';ET.ElementTree(svg).write(path,encoding='utf-8',xml_declaration=True);re=ET.parse(path).getroot();assert len(re.findall('.//'+tag('text')))==sum(counts.values());assert all(not re.findall('.//'+tag(x)) for x in ('image','path','script','foreignObject','line'));print(mode,counts,'private SVG SHA256',hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':main()
