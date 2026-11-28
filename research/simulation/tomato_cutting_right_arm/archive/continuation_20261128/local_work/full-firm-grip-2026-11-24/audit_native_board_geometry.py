from recruitment_screen import *
n=P/'native_recruitment_10';s=json.loads((n/'recruitment_result.json').read_text())['samples'][-1];K=mat(s['knife_pose']);v=np.concatenate(m.handle+m.blade);w=v@K[:3,:3].T+K[:3,3];print('lowest heights',np.unique(np.round(np.sort(w[:,2]-board)[:25],9)))
for ct in s['board_contacts']:
 if ct['force_N']>.01:
  point=np.array(ct['point']);i=np.argmin(np.linalg.norm(w-point,axis=1));print('boardpoint',point,'N',ct['force_N'],'sep',ct['separation_m'],'nearestvertexgap',np.linalg.norm(w[i]-point),'height',w[i,2]-board)
