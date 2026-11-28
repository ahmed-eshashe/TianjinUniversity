exec(open('prepare_route_endpoint.py').read().split('assert')[0])
base=K.copy();rows=[]
for dx,dy,dz in [(x,y,z) for z in [0,.08,.16] for y in [0,.1,.2] for x in [0,.1,-.1]]:
 K=base.copy();K[:3,3]+=np.array([dx,dy,dz]);wt=K[:3,:3]@t+K[:3,3]
 arm,pe,re=m.hand.kin.solve(wt+wr@PALM_OFFSET,wr,old['arm_rad']);rows.append(dict(offset=[dx,dy,dz],pe=pe,re=re,arm=arm.tolist(),K=K.tolist()))
 if pe<.0002 and re<.002:break
best=min(rows,key=lambda x:x['pe']+.15*x['re']);(R/'route_reach_search.json').write_text(json.dumps(rows,indent=2));print(best)
