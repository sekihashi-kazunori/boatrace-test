import pandas as pd,glob
d=pd.concat([pd.read_csv(f,dtype=str) for f in sorted(glob.glob('/home/claude/boatrace-test/keiba/20*.csv'))],ignore_index=True)
