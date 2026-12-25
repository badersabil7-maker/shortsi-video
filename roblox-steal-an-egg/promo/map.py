import xml.etree.ElementTree as E,json,sys
sys.path.insert(0,'/home/user/shortsi-video/roblox-steal-an-egg'); sys.dont_write_bytecode=True
import dragon
def j(g): return dict(name=g.name,pivot=g.pivot,parts=g.parts,groups=[j(x) for x in g.groups])
json.dump(j(dragon.model()),open('d.json','w'))
r=E.parse('/home/user/shortsi-video/roblox-steal-an-egg/StealAnEgg.rbxlx').getroot()
skip=set()
for m in r.iter('Item'):
    if m.get('class')=='Model':
        for i in m.iter('Item'): skip.add(id(i))
o=[];las={}
for f in r.iter('Item'):
    p=f.find('Properties')
    if f.get('class')=='Folder' and p.find("*[@name='Name']").text=='Lasers':
        pass
for i in r.iter('Item'):
    if id(i) in skip or i.get('class') not in('Part','WedgePart','SpawnLocation'): continue
    p=i.find('Properties');g=lambda n:p.find(f"*[@name='{n}']")
    if float(g('Transparency').text)>.95: continue
    c=int(g('Color3uint8').text)&0xffffff
    ball=g('shape') is not None and g('shape').text=='0'
    o.append([1 if ball else 2 if i.get('class')=='WedgePart' else 0,[float(x.text) for x in g('CFrame')],[float(x.text) for x in g('size')],c,int(g('Material').text)==288])
print(len(o));json.dump(o,open('m.json','w'))
