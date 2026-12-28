import sys;sys.path.insert(0,'..')
from act import run
H=lambda t,m,g:([('N',t,m)],g)
run({1:[H('Someone wants slot number one!','joy',.3),H('I asked for one hundred brands. And a small brand already commented.','tell',.35),H('The name is under here.','tell',.35),H("But I can't show you. Not yet.",'low',.4),H("If they say yes, you'll see it right here.",'tell',.35),H('And if they say no, this slot is still free!','joy',.35),H('So, guess what they sell!','tell',.4),H('Because right now,','tell',.05)]},clean=True)
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
