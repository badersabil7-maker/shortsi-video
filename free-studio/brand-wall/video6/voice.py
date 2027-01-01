import sys;sys.path.insert(0,'..')
import act;act.NAT['N']=('am_michael',1,1.13)
H=lambda t,m,g:([('N',t,m)],g)
act.run({1:[H('This man failed five thousand times. Guess the brand!','joy',.35),H('Day six, and I still have no brands.','low',.35),H('That man wanted to build a better vacuum.','tell',.35),H('He made one. It failed. He made another one. It failed again.','tell',.35),H('He tried more than five thousand times!','joy',.4),H('And then, it finally worked.','tell',.4),H('So, which brand is it?','tell',.7),H('Dyson!','joy',.45),H("He is not on my wall. But he didn't stop, so I won't stop!",'joy',.35),H('Because','tell',.04)]},clean=True)
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
