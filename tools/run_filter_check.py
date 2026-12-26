import subprocess, sys, os
sys.path.insert(0, r'D:\dsh\botban\tools')
from build import library_classpath, find_version_dir, MC_DIR
v = find_version_dir('26.3')
vj = v / f"{v.name}.json"
malilib = v / 'mods' / 'malilib-fabric-26.3-0.30.2.jar'
classes = r'D:\dsh\botban\build\26.3\classes'
out = r'D:\dsh\botban\tools\out'
os.makedirs(out, exist_ok=True)
cp = [str(p) for p in library_classpath(MC_DIR, vj)] + [str(v / f"{v.name}.jar"), str(malilib), classes]
sep = os.pathsep
print('classpath entries:', len(cp))
r = subprocess.run(['javac', '-encoding', 'UTF-8', '-cp', sep.join(cp), '-d', out, r'D:\dsh\botban\tools\FilterCheck.java'])
if r.returncode != 0:
    sys.exit(r.returncode)
r = subprocess.run(['java', '-cp', sep.join([out] + cp), 'FilterCheck'])
sys.exit(r.returncode)
