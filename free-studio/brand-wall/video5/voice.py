import sys;sys.path.insert(0,'..')
import act;act.NAT['N']=('am_michael',1,1.13)
H=lambda t,m,g:([('N',t,m)],g)
act.run({1:[H('This logo cost only thirty-five dollars. Guess the brand!','joy',.35),H('A new shoe company needed a logo.','tell',.35),H('So the boss asked a student to draw one.','tell',.35),H('She drew it, and he paid her thirty-five dollars.','tell',.4),H('Today, the whole world knows that logo!','joy',.4),H('So, which brand is it?','tell',.7),H('Nike!','joy',.45),H('And my slot one is still empty. Who is next?','tell',.35),H('Did you know,','tell',.04)]},clean=True)
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
