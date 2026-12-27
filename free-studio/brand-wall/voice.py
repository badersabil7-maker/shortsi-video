import sys;sys.path.insert(0,'..')
from act import run
H=lambda t,m,g:([('N',t,m)],g)
run({1:[H("I'm selling this wall to one hundred brands. And right now, I have zero!",'tell',.3),H('Your brand could be right here.','tell',.3),H('And the first slot is free!','joy',.35),H('The first real brand to comment gets it.','tell',.35),H('But after that, every slot needs a deal.','low',.35),H("Don't have a brand? Tag one you want on this wall.",'tell',.35),H("Every day, one brand gets one slot. And when it's full, it's over.",'tell',.4),H('So, who is going to be number one?','tell',1.3)]},clean=True)
