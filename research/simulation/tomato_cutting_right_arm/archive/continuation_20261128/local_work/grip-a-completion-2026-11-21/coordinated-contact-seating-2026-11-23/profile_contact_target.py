from contact_control import *
from palm_planner import refit,validate
import cProfile,pstats,time
c=json.loads((P/'wrist_tracking_sparse_replay.json').read_text())['samples'][-1]['candidate'];c=dict(c,hand_root_in_knife_m=(np.array(c['hand_root_in_knife_m'])+[.0001,0,0]).tolist());seed=json.loads((P/'wrist_tracking_sparse_replay.json').read_text())['samples'][-1]['audit']['arm_q'];pr=cProfile.Profile();pr.enable();t=time.monotonic();f=refit(c);t1=time.monotonic();r=validate(f,seed);t2=time.monotonic();pr.disable();pr.dump_stats(str(P/'contact_target_profile.stats'));pstats.Stats(pr).sort_stats('cumulative').print_stats(20);(P/'contact_target_timing.json').write_text(json.dumps(dict(refit_s=t1-t,validate_s=t2-t1,passed=r['passed']),indent=2));print('TIMING',t1-t,t2-t1,r['passed'])
