import sys;sys.path.insert(0,'..')
import act;act.NAT['N']=('am_michael',1,1.13)
H=lambda t,m,g:([('N',t,m)],g)
act.run({1:[H('I started messaging brands. Guess how many answered!','joy',.3),H('Day four. I kept checking my phone.','tell',.3),H('One hour. Nothing.','tell',.35),H('Five hours. Still nothing.','low',.5),H('And then, my phone buzzed!','joy',.45),H('It was my mom. Dinner is ready.','low',.5),H('So, how many brands answered? Zero.','tell',.4),H('Which means slot one is still free!','joy',.35),H('And today,','tell',.04)]},clean=True)
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
