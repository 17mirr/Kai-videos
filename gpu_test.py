import bpy,time,sys
s=bpy.context.scene; p=bpy.context.preferences.addons['cycles'].preferences
for t in('OPTIX','CUDA'):
    try:
        p.compute_device_type=t; p.get_devices()
        if any(d.type==t for d in p.devices): break
    except Exception as e: print(e)
for d in p.devices: d.use=(d.type==t); print('DEV',d.name,d.type,d.use)
s.cycles.device='GPU'; s.cycles.denoiser='OPTIX' if t=='OPTIX' else 'OPENIMAGEDENOISE'; s.render.use_persistent_data=True
for (r,sp) in (((1920,1080),32),((1920,1080),64),((3840,2160),64)):
    s.render.resolution_x,s.render.resolution_y=r; s.cycles.samples=sp
    for f in range(1,4):
        t0=time.time(); s.frame_set(f); s.render.filepath=f'/workspace/t_{r[0]}_{sp}_{f}.png'; bpy.ops.render.render(write_still=True); print('RESULT',r,sp,f,round(time.time()-t0,2),flush=True)
