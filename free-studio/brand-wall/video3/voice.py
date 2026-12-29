import sys;sys.path.insert(0,'..')
import act;act.NAT['N']=('am_michael',1,1.13)
H=lambda t,m,g:([('N',t,m)],g)
act.run({1:[H('I need your help!','joy',.3),H('But first, thank you to everyone who supported the last video!','joy',.35),H('Sadly, no brand commented on it.','low',.4),H("So let's get their attention!",'joy',.3),H('Tag a brand you love in the comments!','tell',.35),H('The first real brand to comment gets slot one, for free!','joy',.35),H('So please,','tell',.04)]},clean=True)
import json
J=json.load(open('t1.json'));J['dur']=round(round(J['dur']*30)/30,4);json.dump(J,open('t1.json','w'))
