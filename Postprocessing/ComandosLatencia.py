#Este es el archivo principal que procesa toda la información

import SeleccionFichero
import SegmentacionFases
import comandos
import latencia
import os
import numpy as  np
import pandas as pd

#Latencias medias medidas [0.49  0.42 0.37 0.396 0.38]


# Este programa permite analizar los comandos generados cuando se está en modo joystick
# Se debe testear lo que pasaría con los modos táctiles
# Genera un ComandosLatencia.csv con la siguiente información
'''
Sujeto	Exp	Modo	Logger	Fase	Tini	Tfinal	Duracion	Comandos	Fcom	Tcom	Latencia
S1	0	1	True	1.0	1796116837.0459	1796116871.5438445	34.497944355010986	0	3	0.7237811088562012	0.6379795074462891
S1	0	1	True	1.0	1796116837.0459	1796116871.5438445	34.497944355010986	3	12	19.71790623664856	0.6379795074462891
S1	0	1	True	1.0	1796116837.0459	1796116871.5438445	34.497944355010986	10	5	3.8660366535186768	0.6379795074462891
S1	0	1	True	1.0	1796116837.0459	1796116871.5438445	34.497944355010986	12	4	1.011937141418457	0.6379795074462891
S1	0	1	True	0.0	1796116880.544671	1796116897.04369	16.499018907546997	0	10	0.9857759475708008	0.0
S1	0	1	True	0.0	1796116880.544671	1796116897.04369	16.499018907546997	5	8	6.6884965896606445	0.0
S1	0	1	True	0.0	1796116880.544671	1796116897.04369	16.499018907546997	6	1	0.002162933349609375	0.0
S1	0	1	True	0.0	1796116880.544671	1796116897.04369	16.499018907546997	17	5	3.412763833999634	0.0
'''





def post():
    logger = True   #Indicar si usamos el logger o mcap cuando ponemos a False
    fichero_salida = 'ComandosLatencia.csv'  #Nombre del fichero donde se van acumulando los resultados de los ficheros seleccionados
    sf = SeleccionFichero.SeleccionDirectorio()
    folder_name = sf.main()  # Lee los ficheros de ROS2BAG y LOGGER y los convierte a los csv correspondientes
    Sujeto,Exp,Modo,inicio = sf.leerDatos()  #Leemos Sujeto, Exp, y Modo y el instante donde comienza el experimento en el modo logger
    print('----------------------------')
    print(f'Sujeto:{Sujeto},Exp:{Exp},Modo:{Modo},Inicio:{inicio}')
    print('----------------------------')
    print(f"Nombre del directorio: {folder_name}")
    seg = SegmentacionFases.SegmentacionFases()  #Este fichero selecciona
    #seg.main(folder_name,[Sujeto,Exp,Modo],logger=True)  #La información de Sujeto, exp, modo solo hace falta en modo logger, que es el usado por defecto
    seg.main(folder_name,logger=logger ,pos=inicio)  #La información de Sujeto, exp, modo solo hace falta en modo logger, que es el usado por defecto
    csv_folder_name = seg.leerDirectorio()
    fases = seg.leerFases() #Devuelve las fases en una lista de listas
    print('----------------------------')
    print(f"Fases: {fases}")  # Matriz con los intervalos de tiempo de cada fase.
                              # [fase, inicio, fin, duracion]
    print('----------------------------')
    print(f"Nombre del directorio que contiene los csvs: {csv_folder_name}")

    if Modo !=0:
        com = comandos.comandos()
        com.main(csv_folder_name,fases,dibujar=False)
        res = com.leerDatos()
        print('----------------------------')
        print(f'Comandos:{res}')
        print('----------------------------')
    lat = latencia.latencia()
    lat.main(csv_folder_name,fases,dibujar=False)
    laten,avg,std = lat.leerDatos()
    print('----------------------------')
    print(f'Latencia:{res}, Media:{avg[1]}, Std:{std}')
    print('----------------------------')
    return        

    #información para guardar en el archivo Resultados.csv
    fases=np.array(fases)
    datos=[]
    for n in np.arange(len(fases)):
        #print(f"{fases[n,0]},{jerk[n]},{traj[n][1]}")
        datos.append([Sujeto, Exp, Modo, logger, fases[n,0], fases[n,1], fases[n,2], fases[n,3], res[n][1],res[n][2],res[n][3],laten[n][1] ])
            
    columnas = ['Sujeto', 'Exp', 'Modo', 'Logger','Fase','Tini','Tfinal','Duracion','Comandos','Fcom','Tcom','Latencia']

    df_datos = pd.DataFrame(datos,columns=columnas)
    df_largo = df_datos.explode(["Comandos", "Fcom", "Tcom"], ignore_index=True)
                
    print(df_datos.head())
    if os.path.exists(fichero_salida):
        print(f"El archivo '{fichero_salida}' ya existe. Añadiendo nuevas filas al final...")
        df_largo.to_csv(fichero_salida, mode='a', header=False, sep=';', encoding='utf-8-sig',index=False)
    else:
        print(f"El archivo '{fichero_salida}' no existe. Creándolo por primera vez con cabeceras...")
    
        # Si no existe, lo creamos de forma normal (por defecto escribe las cabeceras)
        df_largo.to_csv(fichero_salida, header=True,sep=';', encoding='utf-8-sig',index=False)
    print('Datos guardados')       


if __name__ == '__main__':
    post()

