import os
import glob
import numpy as np
import pandas as pd
from tqdm import tqdm
import pyvista as pv

# Directorio con los archivos VTU
vtu_dir = "/home/emanuelv/Documents/UofA/TDM/Plane/1/VTK"
output_csv = os.path.join(vtu_dir, "openfoam_data.csv")

vtu_files = sorted(glob.glob(os.path.join(vtu_dir, "*", "internal.vtu")))

print(f"Se encontraron {len(vtu_files)} archivos .vtu")

data_list = []

for f in tqdm(vtu_files, desc="Cargando archivos VTK"):
    try:
        mesh = pv.read(f)
        point_data = mesh.point_data

        data_dict = {}
        # Añadir coordenadas
        data_dict["x"], data_dict["y"], data_dict["z"] = mesh.points[:, 0], mesh.points[:, 1], mesh.points[:, 2]

        # Procesar todos los campos
        for key in point_data.keys():
            arr = point_data[key]
            if arr.ndim == 1:
                data_dict[key] = arr
            elif arr.ndim == 2 and arr.shape[1] == 3:
                data_dict[f"{key}_x"] = arr[:, 0]
                data_dict[f"{key}_y"] = arr[:, 1]
                data_dict[f"{key}_z"] = arr[:, 2]
            else:
                print(f"⚠️ Campo '{key}' con forma inesperada {arr.shape}, se omite")

        # Extraer número de timestep del nombre del archivo
        try:
            timestep = int(os.path.basename(os.path.dirname(f)).split("_")[1])
        except Exception:
            timestep = None
        data_dict["time"] = timestep

        df = pd.DataFrame(data_dict)
        data_list.append(df)

    except Exception as e:
        print(f"Error leyendo {f}: {e}")

# Concatenar todos los datos
if data_list:
    full_df = pd.concat(data_list, ignore_index=True)
    full_df.to_csv(output_csv, index=False)
    print(f"✅ Datos combinados guardados en {output_csv}")
else:
    print("⚠️ No se cargaron datos (verifica rutas o archivos .vtu)")
