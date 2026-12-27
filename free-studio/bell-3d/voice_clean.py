import sys;sys.path.insert(0,'..')
from act import run
N=lambda t,m,g:([('N',t,m)],g)
run({2:[N('Never be outside when the bell stops. I was!','fear',.25),N('Every door was locked! Every window was dark!','panic',.35),N('Then I saw why they hide.','whisper',.4),N('Someone was walking down the street, knocking on every door.','low',.25),N('Three knocks. Then it listened.','whisper',1.0),
([('N','At my house, it knocked.','fear',1.15),('M',"He's already inside.",'cold')],.55),([('K',"No! Mom! I'm out here!",'scream')],.55),N('So I looked up at my bedroom window.','whisper',.6),N('And I waved back at me!','fear',1.5)],
3:[N('Someone with your face is in your bedroom!','fear',.12),N('And he just locked you out.','low',.2),N('The bell was right behind me!','panic',.1),([('K','Mom! Mom! Open the door! Please!','scream')],.45),N('The lock turned. So slowly.','whisper',.75),
([('M','My son is already in bed.','cold')],.4),([('K',"No! Mom, it's me! It's me!",'cry')],.5),([('C','Mommy? Who is at the door?','low')],.45),([('M','Which one of you is my son?','cry')],.6),N('And she slammed the door on me!','panic',.9),N('Then I felt a cold hand.','whisper',.6),
([('B','That is not your mother!','mon')],.65),N('I looked up. They were all waving. Even her.','fear',1.5)]},clean=True)
