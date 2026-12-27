import sys;sys.path.insert(0,'..')
from act import run
H=lambda t,m,g:([('N',t,m)],g)
run({1:[H("I'm selling this wall to one hundred brands. And right now, I have zero!",'tell',.3),H("I have a secret goal. And I'll reveal it when every slot is filled.",'tell',.35),H('Your brand could be right here.','tell',.3),H('And the first slot is free!','joy',.35),H('The first real brand to comment gets it.','tell',.35),H('But after that, every slot needs a deal.','low',.35),H('Every day, one brand gets one slot.','tell',.35),H('Mention the brand you want on this wall!','tell',.4),H('So, who is going to be number one?','tell',.35),H('Because today,','tell',.05)]},clean=True)
# loop: whole number of frames, the last words run into the first line
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
