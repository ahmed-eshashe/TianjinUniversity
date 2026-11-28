from recruitment_screen import *
name=sys.argv[1];p=P/name;initial=json.loads((p/'checkpoint_hold_result.json').read_text())['last'];r=json.loads((p/'inward_result.json').read_text())['samples'][-1];g=[]
for s in [initial,r]:
 K=mat(s['knife_pose']);H=mat(s['hand_pose']);X=np.linalg.inv(K)@H;g.append(m.audit(X[:3,:3],X[:3,3],np.array(s['q'])[ids[7:]])['right_rh_hand_base_link']['handle']['distance_m'])
report=dict(initial_gap_m=g[0],last_gap_m=g[1],actual_progress_m=g[0]-g[1],commanded_path_mm=r['path_mm'],checkpoint=r['checkpoint'],required_progress_m=r['checkpoint']*.001-.0005,passed=g[0]-g[1]>=r['checkpoint']*.001-.0005);(P/(name+'_gap_diagnostic.json')).write_text(json.dumps(report,indent=2));print(report)
