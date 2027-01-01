# Ejecuta un guion dentro de Blender con la salida a un archivo, y avisa al acabar
import sys,traceback,os
a=sys.argv[sys.argv.index('--')+1:];guion,log=a[0],a[1]
sys.path.insert(0,os.path.dirname(guion))
f=open(log,'w',encoding='utf-8',buffering=1);sys.stdout=sys.stderr=f
sys.argv=[guion]+a[2:];ok='OK'
try:exec(compile(open(guion,encoding='utf-8').read(),guion,'exec'),{'__name__':'__main__','__file__':guion})
except BaseException:
    traceback.print_exc(file=f);ok='ERROR'
f.flush();open(log+'.fin','w').write(ok)
os._exit(0)
