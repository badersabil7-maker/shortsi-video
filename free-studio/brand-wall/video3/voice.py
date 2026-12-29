import sys;sys.path.insert(0,'..')
import act;act.NAT['N']=('am_michael',1,1.13)
H=lambda t,m,g:([('N',t,m)],g)
act.run({1:[H('I need your help!','joy',.3),H('Day three, and everyone is commenting channels.','tell',.25),H('But this wall is only for brands!','tell',.35),H('A brand sells something. Like shoes, candy, or a game.','tell',.35),H('So, tag a brand you love. Or comment your own!','tell',.35),H('The first real brand to comment gets slot one, for free!','joy',.35),H("So please,",'tell',.04)]},clean=True)
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
