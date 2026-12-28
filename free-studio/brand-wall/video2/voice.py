import sys;sys.path.insert(0,'..')
from act import run
H=lambda t,m,g:([('N',t,m)],g)
run({1:[H('My wall is still empty!','joy',.3),H('One hundred slots, and zero brands.','tell',.35),H("I can't start this series without the first one.",'low',.4),H('And the first slot is free!','joy',.35),H('So, mention your brand in the comments!','tell',.4),H('You could be number one.','tell',.4),H('Because right now,','tell',.05)]},clean=True)
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
