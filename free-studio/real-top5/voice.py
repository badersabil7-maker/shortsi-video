import sys;sys.path.insert(0,'..')
from act import run
N=lambda t,m,g:([('N',t,m)],g);X=lambda w,t,m,g:([(w,t,m)],g);Q=lambda d:([('Q','',d)],.05)
run({1:[N('You should never trust the cat at number one.','tell',.3),
N('Five. You just gave your dog a bath.','tell',.5),X('V','Dirt! I missed you!','joy',1.0),
N('Four. Your friend wants to tell you about a dream.','tell',.15),Q(1.5),
N('Three. You buy a robot vacuum.','tell',.4),X('K','Hey. Who are you?','tell',.7),X('K','Come back!','joy',.8),
N('Two. You tell your dog to smile for the camera.','tell',.2),X('V',"I'm coming!",'joy',.2),Q(1.5),
N('One. Your cat says he is not hungry.','tell',.3),X('K','I was just looking!','fear',.5),N('And now he thinks nobody can see him.','low',1.5)]},clean=True)
