# Para colocar al loro: giros en los ejes del modelo (x: su izquierda, y: hacia su espalda, z: arriba), en grados y sobre lo que ya gire su padre
import bpy, math
import numpy as np
from mathutils import Quaternion, Vector, Matrix
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
def q(eje, g): return Quaternion(Vector(eje), math.radians(g))
class Loro:
    def __init__(s, es): s.es = es; s.B = {b.name: b.matrix_local.to_quaternion() for b in es.data.bones}; s.par = {L: list(es['parpados'][L]) for L in 'LR'}
    def gira(s, h, giro): p = s.es.pose.bones[h]; p.rotation_mode = 'QUATERNION'; B = s.B[h]; p.rotation_quaternion = B.inverted() @ giro @ B
    def mueve(s, h, v): p = s.es.pose.bones[h]; p.location = s.B[h].inverted() @ Vector(v)
    def limpia(s):
        for p in s.es.pose.bones: p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
    def parpado(s, L, cierra, bajo=.15):               # 0 abierto, 1 cerrado; bajo: qué parte pone el de abajo
        su, ba = s.par[L]; re = su - ba + 4.5; p = s.es.pose.bones['parpado.' + L]; p.rotation_mode = 'XYZ'; p.rotation_euler = (math.radians(-re * cierra * (1 - bajo)), 0, 0); p = s.es.pose.bones['bajo.' + L]; p.rotation_mode = 'XYZ'; p.rotation_euler = (math.radians(re * cierra * bajo), 0, 0)
    def mira(s, h=0, v=0):                             # los dos ojos: h hacia su izquierda, v hacia arriba
        for L in 'LR': s.gira('ojo.' + L, q(Z, h) @ q(X, -v))
    def pico(s, abre): s.gira('pico', q(X, abre))      # en positivo se abre; el modelo viene entreabierto
    def ala(s, L, baja=0, tuerce=0, atras=0, codo=(0, 0, 0), punta=(0, 0, 0)):      # baja: hacia el cuerpo; tuerce: la cara de fuera hacia el lado; atras: la punta hacia la espalda
        k = 1 if L == 'L' else -1; eje = (Vector(s.es.data.bones['ala3.' + L].tail_local) - Vector(s.es.data.bones['ala1.' + L].head_local)).normalized(); f = lambda a: q(X, a[2]) @ q(Y, k * a[0]) @ q(eje, k * a[1]); s.gira('ala1.' + L, f((baja, tuerce, atras))); s.gira('ala2.' + L, f(codo)); s.gira('ala3.' + L, f(punta))
