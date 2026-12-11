# AFRM financials + derived metrics. $M. Sources: 10-Q Q1 FY27 (filed 2026-11-05), FQ4'26 shareholder letter (8-K 2026-08-27),
# 10-Q Q3 FY26, 10-K FY25. Retrieved 2026-12-10/11 via cached copies.
import json
Q = {  # quarter: rev, opinc, ni, ocf, capex, sbc
 'Q1FY26 (Jul-Sep25)': dict(rev=933.3, oi=63.7, ni=80.694, ocf=374.572, capex=54.365, sbc=85.853, warr=40.977),
 'Q3FY26 (Jan-Mar26)': dict(rev=1038.765, oi=88.429, ni=102.900),
 'Q4FY26 (Apr-Jun26)': dict(rev=1165.960, oi=147.261, ni=1616.613, ocf=296.163, capex=66.872, sbc=67.181),
 'Q1FY27 (Jul-Sep26)': dict(rev=1262.216, oi=187.052, ni=164.166, ocf=207.077, capex=62.509, sbc=55.702, warr=48.040),
}
FY = {
 'FY23': dict(rev=1587.985, oi=-1200.862, ni=-985.345, ocf=12.181, capex=120.775, sbc=451.709, orig=13586.251, sale=1582.501, rep=10028.452, wsh=295.343),
 'FY24': dict(rev=2322.999, oi=-615.847, ni=-517.757, ocf=450.138, capex=159.296, sbc=344.511, orig=21488.547, sale=6058.799, rep=14147.034, wsh=309.857),
 'FY25': dict(rev=3224.412, oi=-87.273, ni=52.186, ocf=793.909, capex=192.189, sbc=321.433, orig=32545.595, sale=12572.254, rep=18655.657, wsh=322.852, warr=271.562),
 'FY26': dict(rev=4261.082, oi=416.977, ni=1929.793, ocf=1230.974, capex=238.346, sbc=304.671, orig=46660.265, sale=19683.618, rep=24652.096, wsh=335.155, warr=192.278, tax_benefit=1447.520),
}
Q1_27=dict(orig=13792.617, sale=5834.184, rep=7486.203); Q1_26=dict(orig=9797.362, sale=4282.839, rep=5359.253)
# derived Q2FY26 = 9M - Q1 - Q3
nine=dict(rev=3095.122, oi=269.716, ni=313.180, ocf=934.811, capex=171.474, sbc=237.490)
q2=dict(rev=nine['rev']-933.3-1038.765, oi=nine['oi']-63.7-88.429, ni=nine['ni']-80.694-102.900)
print('Q2FY26 derived',q2, 'Q2+Q3 OCF',nine['ocf']-374.572)
ttm=dict(rev=q2['rev']+1038.765+1165.960+1262.216, oi=FY['FY26']['oi']-63.7+187.052)
ttm['ni']=FY['FY26']['ni']-80.694+164.166
ttm['ocf']=1230.974-374.572+207.077; ttm['capex']=238.346-54.365+62.509; ttm['sbc']=304.671-85.853+55.702
ttm['warr']=192.278-40.977+48.040
ttm['ni_ex']=ttm['ni']-1447.520
print('TTM',{k:round(v,1) for k,v in ttm.items()})
print('oi check sum quarters',q2['oi']+88.429+147.261+187.052)
ttm['fcf_A']=ttm['ocf']-ttm['capex']
net_hfi=lambda d:d['orig']-d['sale']-d['rep']
ttm_nhfi=net_hfi(FY['FY26'])-net_hfi(Q1_26)+net_hfi(Q1_27)
ttm['fcf_B']=ttm['fcf_A']-ttm_nhfi
print('net HFI invest TTM',round(ttm_nhfi,1),'FCF A',round(ttm['fcf_A'],1),'FCF B',round(ttm['fcf_B'],1))
for k,v in FY.items():
    n=net_hfi(v); a=v['ocf']-v['capex']; b=a-n
    print(k,'rev',v['rev'],'FCF_A',round(a,1),'net HFI inv',round(n,1),'FCF_B',round(b,1),'FCFmargin A %.1f B %.1f'%(a/v['rev']*100,b/v['rev']*100),'SBC%% rev %.1f'%(v['sbc']/v['rev']*100), 'opm %.1f'%(v['oi']/v['rev']*100))
print('TTM margins: opm %.1f fcfA %.1f fcfB %.1f sbc %.1f sbc+warr %.1f'%(ttm['oi']/ttm['rev']*100,ttm['fcf_A']/ttm['rev']*100,ttm['fcf_B']/ttm['rev']*100,ttm['sbc']/ttm['rev']*100,(ttm['sbc']+ttm['warr'])/ttm['rev']*100))
print('Q rev yoy Q1FY27 %.1f; FY26 yoy %.1f; FY25 yoy %.1f; FY24 yoy %.1f'%((1262.216/933.3-1)*100,(4261.082/3224.412-1)*100,(3224.412/2322.999-1)*100,(2322.999/1587.985-1)*100))
cagr=(4261.082/1587.985)**(1/3)-1; print('Rev CAGR FY23-26 %.1f%%'%(cagr*100))
# FCF/share CAGR
for lab,(a,b,n) in {'A FY24->FY26':(450.138-159.296,1230.974-238.346,2)}.items():
    print(lab,'FCF',a,b,'cagr %.1f%%'%(((b/a)**(1/n)-1)*100))
print('FY23 FCF_A',12.181-120.775,'(negative base)')
# V7 3-yr
ocf3=450.138+793.909+1230.974; ni3=-517.757+52.186+1929.793; ni3x=ni3-1447.520
print('3yr OCF %.1f NI %.1f ratio %.2f; ex-benefit NI %.1f ratio %.1f'%(ocf3,ni3,ocf3/ni3,ni3x,ocf3/ni3x))
nh3=sum(net_hfi(FY[k]) for k in ('FY24','FY25','FY26'))
print('3yr net HFI inv %.1f ; OCF-capex-nHFI %.1f'%(nh3,ocf3-(159.296+192.189+238.346)-nh3), 'OCF after net HFI',ocf3-nh3)
# Shares
s24=267.305456+43.747575; s25=284.378565+40.734234; s9=298.389237+40.530194
print('period-end sh 6/24 %.2f 6/25 %.2f 9/26 %.2f'%(s24,s25,s9))
print('CAGR 6/24->9/26 (2.25y) %.2f%%'%(((s9/s24)**(1/2.25)-1)*100), 'wtd basic FY23->FY26 %.2f%%'%(((335.155/295.343)**(1/3)-1)*100), '6/24->6/25 %.1f%%'%((s25/s24-1)*100),'6/25->9/26 (1.25y) %.2f%%'%(((s9/s25)**(1/1.25)-1)*100))
print('diluted wtd yoy Q1: %.2f%%; FY26 vs FY25 %.2f%%'%((351.8/348.3-1)*100,(348.846647/341.023566-1)*100))
print('SBC+warr FY26 %.1f (%.1f%% rev); + net-share-settlement taxes 325.2 = %.1f'%(304.671+192.278,(304.671+192.278)/4261.082*100,304.671+192.278+325.217))
print('SBC pct of TTM NI ex-release %.0f'%(ttm['sbc']/ttm['ni_ex']*100))
# ROE
roe_fy26_ex=(1929.793-1447.520)/((3069.009+5483.824)/2)*100
print('ROE FY26 ex-release (avg 6/25,6/26 eq) %.1f%%; reported %.1f%%'%(roe_fy26_ex,1929.793/((3069.009+5483.824)/2)*100))
print('ROE FY26 ex-release on ending equity %.1f%%; FY25 on ending equity %.1f%%'%((1929.793-1447.520)/5483.824*100,52.186/3069.009*100))
print('TTM NI ex-release / avg(6/25 eq, 9/26 eq) %.1f%% (mixed-date avg, disclosed)'%(ttm['ni_ex']/((3069.009+5750)/2)*100))
print('Equity ex-DTA 6/30/26 %.1f ; DTA %.1f'%(5483.824-1467.036,1467.036))
# credit
print('provision TTM',796.650-162.752+259.357,'as %% of TTM rev %.1f'%((796.650-162.752+259.357)/ttm['rev']*100))
print('provision+loss on purchase commitment Q1FY27 %.1f vs %.1f (%.0f%% yoy)'%(259.357+82.573,162.752+71.552,((259.357+82.573)/(162.752+71.552)-1)*100))
print('provision yoy %.0f%%; GMV yoy %.0f%%'%((259.357/162.752-1)*100,34))
print('provision pct GMV Q1FY27 %.2f vs %.2f'%(259.357/14400*100,162.752/10800*100))
print('allowance pct HFI 636.124/10114.597 = %.2f%%'%(636.124/10114.597*100))
print('platform portfolio 21.6B vs HFI 10.115B => third-party/other %.1fB (derived)'%(21.6-10.115))
json.dump(ttm,open('/home/claude/hedgefund/research/_calc/2026-12-11-afrm-fin.json','w'),indent=1)
