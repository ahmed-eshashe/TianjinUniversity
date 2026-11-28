# Preserve response records in their own subdirectory before any opening test.
response_parent=out
out=response_parent/'response'
out.mkdir()
# Prerequisite evidence is copied, not changed.
(out/'orientation_result.json').write_text((response_parent/'orientation_result.json').read_text())
exec(compile(Path('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/restoring-response-2026-11-23'+'/x_only_hook.py').read_text(),'/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/restoring-response-2026-11-23'+'/x_only_hook.py','exec'),globals())
response_data=json.loads((out/'open_result.json').read_text())
response_rows=response_data['samples']
def response_mean(tag):
 rows=[x for x in response_rows if x['stage']==tag]
 if not rows:return None
 end=rows[-1]['elapsed_s'];return np.mean([x['knife_pose'][:3] for x in rows if x['elapsed_s']>=end-.5],axis=0)
a=response_mean('initial_hold');b=response_mean('x_plus_hold');dx=float(b[0]-a[0]) if a is not None and b is not None else None
response_accept=dict(protocol_completed=response_data['passed'],all_windows_supported=all(x['four_contact_support'] for x in response_rows),knife_x_shift_m=dx,passed=bool(response_data['passed'] and response_rows and all(x['four_contact_support'] for x in response_rows) and dx is not None and dx<-.00002))
(response_parent/'response_acceptance.json').write_text(json.dumps(response_accept,indent=2));print('RESPONSE_ACCEPTANCE',response_accept,flush=True)
out=response_parent
if response_accept['passed']:
 exec(compile(Path('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/restoring-response-2026-11-23'+'/restoring_hook.py').read_text(),'/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/restoring-response-2026-11-23'+'/restoring_hook.py','exec'),globals())
else:
 (out/'opening_not_started.json').write_text(json.dumps(dict(reason='Isolated positive-X response did not repeat with continuous support',response_acceptance=response_accept),indent=2))
