from pathlib import Path
import ast,textwrap,shutil
w=Path('.');S=w.resolve().parent/'vision_knife_pickup_generalization_20261114_v33'
for name in ['grasp_selector_v01.py']:shutil.copy2(S/name,w/name)
legacy=(S/'hybrid_pickup_v14.py').read_text();tick=textwrap.dedent(legacy[legacy.index(' def tick('):legacy.index(' def route(')]);ast.parse(tick);(w/'controller_legacy_v14.py').write_text(tick)
def seq(source,start):
 a=source.rindex(start);b=source.index(" capture('final')",a);t=textwrap.dedent(source[a:b]);ast.parse(t);return t
old=seq(legacy,' pre=contact_T.copy();pre[2,3]+=.045');old=old.replace(" phase='hold'\n for _", " phase='hold';hold=0.;reference=None\n for _");(w/'sequence_legacy_v01.py').write_text(old)
for actor,dest in [('actor_tripod_v05.py','sequence_medium_v01.py'),('actor_tripod_v06.py','sequence_guarded_v01.py')]:
 t=seq((w/actor).read_text()," contact_T=np.array(prediction['hand_target_world'])");(w/dest).write_text(t)
s=(w/'actor_tripod_v06.py').read_text();s=s.replace("if phase=='descend' and max(last['loads']", "if phase=='descend' and grasp_profile=='tripod_guarded' and max(last['loads']",1)
a=s.index(" contact_T=np.array(prediction['hand_target_world'])");b=s.index(" capture('final')",a)
choose=''' from grasp_selector_v01 import GraspSelector
 from grasp_vision_v02 import prepare_image
 selector_path=W/'policies/grasp_selector_v01/best.pt';selector_saved=torch.load(selector_path,map_location='cpu',weights_only=False)
 assert selector_saved['selector_source_hash']==hashlib.sha256((W/'grasp_selector_v01.py').read_bytes()).hexdigest()
 selector=GraspSelector();selector.load_state_dict(selector_saved['selector_state_dict']);selector.eval()
 assert selector_saved['classes']==[['short',0],['short',180],['wide',0],['wide',180],['medium',0],['medium',180]],selector_saved['classes']
 with torch.no_grad():class_prob=selector(prepare_image(rgb[None],depth[None],'cpu')).softmax(-1)[0].numpy()
 style_scores=np.array([class_prob[[0,2,3]].sum(),class_prob[[4,5]].sum(),class_prob[1]]);style=int(style_scores.argmax());grasp_profile=['legacy','tripod_medium','tripod_guarded'][style]
 profile_selection=dict(profile=grasp_profile,confidence=float(style_scores[style]),style_probabilities=style_scores.tolist(),class_probabilities=class_prob.tolist(),source='current head RGB-D only',external_family_or_rest_pose_input=False,checkpoint=str(selector_path.resolve()),checkpoint_sha256=hashlib.sha256(selector_path.read_bytes()).hexdigest())
 (out/'grasp_profile_selection.json').write_text(json.dumps(profile_selection,indent=2))
 if style_scores[style]<.95:raise ValueError(('Visual grasp profile uncertain before approach',style_scores.tolist()))
 if grasp_profile=='legacy':
  row=json.loads((W/'reports/pinch_geometry02.json').read_text());grasp_hand=np.array(row['hand_joint_rad']);pre_hand=grasp_hand.copy();pre_hand[1]=max(.015,pre_hand[1]-.07);pre_hand[2:]-=.10
  args.thumb_effort=.65;args.finger_effort=.1;args.lift=.12;args.lift_seconds=6.
  contact_T=np.array(prediction['base_hand_target_world'])
  controller_source=(W/'controller_legacy_v14.py').read_text();exec(compile(controller_source,str(W/'controller_legacy_v14.py'),'exec'),globals());(out/'selected_controller.py').write_text(controller_source)
 sequence_name={'legacy':'sequence_legacy_v01.py','tripod_medium':'sequence_medium_v01.py','tripod_guarded':'sequence_guarded_v01.py'}[grasp_profile]
 (out/'selected_execution_configuration.json').write_text(json.dumps(dict(profile=grasp_profile,args={k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},hand_configuration=row,sequence=sequence_name,selector=profile_selection,original_physics_limits_unchanged=True),indent=2))
 sequence_source=(W/sequence_name).read_text();(out/'selected_sequence.py').write_text(sequence_source)
 exec(compile(sequence_source,str(W/sequence_name),'exec'),globals())
'''
s=s[:a]+choose+s[b:];ast.parse(s);(w/'actor_multi_grasp_v01.py').write_text(s)
print('Prepared image-selected library. No runtime family or rest-pose labels used. Native verification pending.')
