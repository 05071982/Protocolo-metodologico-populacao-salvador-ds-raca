# Espelho, em pandas, dos passos do fluxo Alteryx (mesmas operações: FLOOR, ordenação, RecordID, MIN por grupo)
import pandas as pd, numpy as np, sys
C='/tmp/teste/alteryx/coeficientes/'; ANO=int(sys.argv[1]); TOTAL=float(sys.argv[2])
cd=pd.read_csv(C+'coef_ds_celula.csv',float_precision='round_trip'); cu=pd.read_csv(C+'coef_unidade.csv',float_precision='round_trip'); ci=pd.read_csv(C+'coef_idade.csv',float_precision='round_trip'); z=pd.read_csv(C+'bairros_sem_populacao.csv')
T=np.floor(TOTAL+0.5)
d=cd[cd.ANO==ANO].copy(); d['EXP']=d.S*T; d['FL']=np.floor(d.EXP); d['FR']=d.EXP-d.FL
d['FALTA']=T-d.FL.sum()
d=d.sort_values(['FR','ORDEM'],ascending=[False,True]); d['RID']=np.arange(1,len(d)+1)
d['XD']=d.FL+(d.RID<=d.FALTA)
u=cu.merge(d[['DS','SEXO','FXET','RACA','XD']],on=['DS','SEXO','FXET','RACA'])
u['X']=u.XD*u.SH; u['FL']=np.floor(u.X+1e-9); u['FR']=u.X-u.FL
g=['DS','SEXO','FXET','RACA']
u['FALTA']=u.XD-u.groupby(g).FL.transform('sum')
u=u.sort_values(g+['FR','UNIDADE'],ascending=[True]*4+[False,True]); u['RID']=np.arange(1,len(u)+1)
u['POS']=u.RID-u.groupby(g).RID.transform('min')+1
u['FREQ']=(u.FL+(u.POS<=u.FALTA)).astype(int); u['ANO']=ANO
z=z.assign(ANO=ANO,FREQ=0)
tab=pd.concat([u[['ANO','DS','COD_PB','COD_BAIRRO','FXET','SEXO','RACA','FREQ']],z[['ANO','DS','COD_PB','COD_BAIRRO','FXET','SEXO','RACA','FREQ']]])
tab=tab.groupby(['ANO','DS','COD_PB','COD_BAIRRO','FXET','SEXO','RACA'],as_index=False).FREQ.sum()
f=u.groupby(['DS','SEXO','FXET'],as_index=False).FREQ.sum().rename(columns={'FREQ':'TOT_F'})
i=ci[ci.ANO==ANO].merge(f,on=['DS','SEXO','FXET']); i['X']=i.Q*i.TOT_F; i['FL']=np.floor(i.X); i['FR']=i.X-i.FL
h=['DS','SEXO','FXET']; i['FALTA']=i.TOT_F-i.groupby(h).FL.transform('sum')
i=i.sort_values(h+['FR','IDADE'],ascending=[True]*3+[False,True]); i['RID']=np.arange(1,len(i)+1)
i['POS']=i.RID-i.groupby(h).RID.transform('min')+1; i['FREQ']=(i.FL+(i.POS<=i.FALTA)).astype(int); i['ANO']=ANO
tab.to_csv('/tmp/alx_tab.csv',index=False); i[['ANO','DS','SEXO','IDADE','FXET','FREQ']].to_csv('/tmp/alx_idade.csv',index=False)
print('total',tab.FREQ.sum())
