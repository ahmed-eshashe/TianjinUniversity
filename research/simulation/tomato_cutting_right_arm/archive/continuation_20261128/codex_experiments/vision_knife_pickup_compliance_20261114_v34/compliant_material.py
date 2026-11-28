"""Apply an isolated, uncalibrated compliant material to distal finger colliders."""
import json
from pxr import UsdShade,UsdPhysics,PhysxSchema

def apply(stage,out):
    selected=[]
    for p in stage.Traverse():
        path=str(p.GetPath())
        if '/right_rh_' in path and '_distal/' in path and p.HasAPI(UsdPhysics.CollisionAPI) and UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get()!=False:
            old,_=UsdShade.MaterialBindingAPI(p).ComputeBoundMaterial('physics')
            assert old and old.GetPrim().IsValid(),path
            old_api=UsdPhysics.MaterialAPI(old.GetPrim())
            vals=[old_api.GetStaticFrictionAttr().Get(),old_api.GetDynamicFrictionAttr().Get(),old_api.GetRestitutionAttr().Get()]
            assert all(abs(a-b)<1e-6 for a,b in zip(vals,[.8,.6,0.])),(path,vals)
            selected.append((p,str(old.GetPath()),vals))
    assert len(selected)==5,[(str(p.GetPath()),m) for p,m,v in selected]
    material=UsdShade.Material.Define(stage,'/IsolatedCompliantFingertip');p=material.GetPrim();api=UsdPhysics.MaterialAPI.Apply(p)
    api.CreateStaticFrictionAttr(.8);api.CreateDynamicFrictionAttr(.6);api.CreateRestitutionAttr(0.)
    physx=PhysxSchema.PhysxMaterialAPI.Apply(p);physx.CreateCompliantContactStiffnessAttr(20000.);physx.CreateCompliantContactDampingAttr(10.);physx.CreateCompliantContactAccelerationSpringAttr(False)
    audit=[]
    for prim,old,vals in selected:
        UsdShade.MaterialBindingAPI.Apply(prim).Bind(material,bindingStrength=UsdShade.Tokens.strongerThanDescendants,materialPurpose='physics')
        bound,_=UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial('physics');assert bound.GetPath()==material.GetPath()
        audit.append(dict(collider=str(prim.GetPath()),previous_material=old,new_material=str(bound.GetPath()),friction_restitution=vals))
    (out/'compliant_material.json').write_text(json.dumps(dict(uncalibrated=True,force_spring=True,stiffness_N_m=20000.,damping_N_s_m=10.,maximum_compression_m=.0005,bindings=audit),indent=2))
    return [str(p.GetParent().GetPath()) for p,_,_ in selected]
