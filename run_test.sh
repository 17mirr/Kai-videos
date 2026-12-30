set -x; cd /workspace; true
python3 --version
for p in aa ab; do wget -q https://raw.githubusercontent.com/17mirr/Kai-videos/main/test.blend.part_$p; done; cat test.blend.part_* > test.blend; md5sum test.blend
wget -q https://raw.githubusercontent.com/17mirr/Kai-videos/main/gpu_test.py
apt-get install -y -qq libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 libxrender1 >/dev/null 2>&1
pip install -q uv; uv venv -q -p 3.13 bv; uv pip install -q -p bv/bin/python bpy==5.3.1
sed -i 's#^import bpy,time,sys#import bpy,time,sys; bpy.ops.wm.open_mainfile(filepath="/workspace/test.blend")#' gpu_test.py
bv/bin/python gpu_test.py 2>&1 | grep -E "DEV|RESULT|Error" | tee result.txt
nvidia-smi --query-gpu=utilization.gpu,memory.used,name --format=csv
ls -la /workspace/*.png | head -20
echo ALLDONE
