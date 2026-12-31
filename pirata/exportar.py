# Lleva al juego lo que hayas cambiado en pirata.blend: crea juego/assets/pirata.glb. Sobrescribe el que haya.
# En Blender, con pirata.blend abierto y guardado: pestaña Scripting, abre este archivo y ejecútalo.
# Sin abrirlo: blender --background pirata.blend --python exportar.py
import os

import bpy

SALIDA = os.path.normpath(os.path.join(os.path.dirname(bpy.data.filepath), '..', 'juego', 'assets', 'pirata.glb'))

bpy.ops.export_scene.gltf(
    filepath=SALIDA,
    export_format='GLB',
    export_yup=True,
    export_extras=True,                      # los datos de las manos (propiedad «suyo» de la escena)
    export_apply=False,
    export_cameras=False,
    export_lights=False,
    export_image_format='AUTO',
    # cada movimiento es una pista NLA; van silenciadas para poder ver la pose
    export_animations=True,
    export_animation_mode='NLA_TRACKS',
    export_force_sampling=True,
    export_frame_range=False,
    export_reset_pose_bones=False,
    export_optimize_animation_size=True,
    export_skins=True,
    export_all_influences=False,
    export_morph=True,
    export_morph_normal=True,
    export_try_sparse_sk=True,
)
print('Creado', SALIDA, round(os.path.getsize(SALIDA) / 1e6, 1), 'MB')