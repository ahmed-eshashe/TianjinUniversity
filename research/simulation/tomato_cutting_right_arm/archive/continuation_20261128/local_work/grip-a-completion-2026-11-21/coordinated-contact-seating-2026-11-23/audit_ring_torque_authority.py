from contact_control import *
from wrench_model import build
nodes=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];rows=[]
for i in [0,16,28,35,68,100,245,300,345,390,404,500,663]:
 c=nodes[i]['candidate'];b=build(m,c,threshold=.0001);ringrow=(b['P']@b['G'])[4];coeff=b['T'][4,ringrow>.5];q=np.array(c['joint_rad']);lo=max(-.3,3*(limits[4,0]-q[4]),-.028*3);maxforce=float(lo/coeff.max()) if np.all(coeff<0) else None;r=dict(index=i,ring_joint_rad=float(q[4]),torque_per_normal_range_m=[float(coeff.min()),float(coeff.max())],closing_torque_min_Nm=lo,normal_upper_bound_N=maxforce);rows.append(r);print(r,flush=True)
(P/'ring_torque_authority_audit.json').write_text(json.dumps(dict(samples=rows,scope='Offline necessary bound from unchanged ring preload/torque bounds and friction rays; does not establish full equilibrium feasibility or measured native force.'),indent=2))
