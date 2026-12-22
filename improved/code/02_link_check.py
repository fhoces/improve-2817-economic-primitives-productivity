"""Counts only: how many usage tasks link to the time-share file. No productivity number."""
import sys, pathlib, pandas as pd
from link import link, norm, bare
R=pathlib.Path(sys.argv[1]); 
s=pd.read_csv(R/'onet/onet_task_statements_20_1.csv',dtype=str); m=pd.read_csv(R/'onet/task_matches.csv',dtype=str)
t=pd.read_csv(R/'timeshare/robot_exposure_tasks.csv',usecols=['onetsoc_code','task_id','task_statement','time_share'],dtype={'task_id':str})
o=pd.read_csv(R/'oews/national_M2024_dl.csv',dtype=str); o=o[o.O_GROUP=='detailed']
soc=set(o.OCC_CODE); c=pd.Series(t.onetsoc_code.unique()); print('29.3 occs',len(c),'6-digit',c.str[:7].nunique(),'six-digit not in OEWS',sorted(set(c.str[:7])-soc)); print('OEWS detailed',len(soc),'without tasks',len(soc-set(c.str[:7])), sorted(soc-set(c.str[:7]))[:80])
print(o[['TOT_EMP','A_MEAN']].isin(['*','**','#']).sum(), o[o.A_MEAN.isin(['*','**','#'])][['OCC_CODE','OCC_TITLE','TOT_EMP','H_MEAN','A_MEAN']].to_string())
known=set(s.Task.map(bare))
for f in ['aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv','aei_raw_1p_api_2025-11-13_to_2025-11-20.csv']:
    d=pd.read_csv(R/'aei'/f,low_memory=False); g=d[(d.geography=='global')&(d.facet=='onet_task')&(d.variable=='onet_task_count')].set_index('cluster_name').value
    g=g[~g.index.isin(['none','not_classified'])]; k=g[g>=200]
    print(f,'tasks',len(g),'>=200',len(k),'in 20.1 text',sum(bare(x) in known for x in k.index))
    L=link(k.index,s,t,m); u=L.drop_duplicates('task').set_index('task').rule
    print(pd.DataFrame({'tasks':u.value_counts(),'share_of_records':k.groupby(u).sum()/k.sum()}).sort_index()); print('links per task',L[L.row>=0].groupby('task').size().describe()[['mean','max']].to_dict())
    n=u[u.str.startswith('5')].index; print(k[n].sort_values(ascending=False).head(12).to_string())
