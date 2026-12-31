import sys;sys.path.insert(0,'..')
import act;act.NAT['N']=('am_michael',1,1.13)
H=lambda t,m,g:([('N',t,m)],g)
act.run({1:[H('A student drew this logo for thirty-five dollars. Guess the brand!','joy',.3),H("The boss didn't even love it.",'low',.3),H('But he thought it would grow on him.','tell',.35),H('Twelve years later, he gave her a gold ring with a diamond.','tell',.3),H('And five hundred shares of the company!','joy',.4),H('So, which brand is it?','tell',.7),H('Nike!','joy',.45),H('And my slot one is still empty. Who is next?','tell',.35),H('Did you know,','tell',.04)]},clean=True)
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
