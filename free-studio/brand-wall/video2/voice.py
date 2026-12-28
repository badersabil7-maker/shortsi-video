import sys;sys.path.insert(0,'..')
import act;act.NAT['N']=('am_michael',1,1.13)  # a little faster than video 1 (1.04), natural speech, no pitch tool
H=lambda t,m,g:([('N',t,m)],g)
act.run({1:[H('Day two, and my wall is still empty!','joy',.25),H('One hundred slots, and zero brands.','tell',.35),H("I can't start this series without you.",'sad',.6),H('And the first slot is free!','joy',.25),H('So, mention your brand in the comments!','tell',.3),H('You could be number one.','tell',.3),H('Because today is','tell',.04)]},clean=True)
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
