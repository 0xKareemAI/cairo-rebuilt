import bpy,glob,os,pickle,numpy as np
K=['Pelvis','Spine','Spine1','Spine2','Neck','Head']+[s+b for s in('L ','R ') for b in('Clavicle','UpperArm','Forearm','Hand','Finger0','Finger1','Finger2','Finger21','Finger3')]+[s+b for s in('L ','R ') for b in('Thigh','Calf','Foot','Toe0')]
out={}
for f in sorted(glob.glob('./work/c_people/_w/rb/Assets/Animations/*/*.fbx')):
    n=os.path.basename(f)[:-8]
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f,automatic_bone_orientation=False)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene;a=arm.animation_data.action;fr=a.frame_range
    k=[b for b in K if 'Bip01 '+b in arm.pose.bones];M=[];O=[]
    st=2 if fr[1]-fr[0]>60 else 1
    for q in range(int(fr[0]),int(fr[1])+1,st):
        sc.frame_set(q);bpy.context.view_layer.update();mw=np.array(arm.matrix_world);O.append(mw)
        M.append([mw@np.array(arm.pose.bones['Bip01 '+b].matrix) for b in k])
    M=np.array(M);print('##',n,'fps',sc.render.fps,'range',tuple(fr),'pel',M[0,0,:3,3].round(3),M[-1,0,:3,3].round(3),'loop',np.abs(M[0,:,:3,:3]-M[-1,:,:3,:3]).max().round(3),'missing',set(K)-set(k),flush=True)
    out[n]=dict(M=M.astype(np.float32),fps=sc.render.fps/st,k=k)
pickle.dump(out,open('anims.pkl','wb'))
