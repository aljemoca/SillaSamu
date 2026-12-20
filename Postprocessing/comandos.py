import numpy as np
from scipy.signal import savgol_filter
import pandas as pd
import matplotlib.pyplot as plt



# Analizar desde Start hasta Stop por cada fase
'''Hay que revisar este fichero para TACTILES'''

class comandos:

    def __init__(self):
        self.comandos_list=[]
 
    def leerDatos(self):
        return self.comandos_list
       
   

    def calcula_comandos(self,data,t,dibujar=False):
        '''Esta función devuelve tres listas. La primera contiene
        el conjunto de comandos de la fase; la segunda, el número
        de veces que se repite cada uno; la tercera, el tiempo que
        ha estado cada una. OJO, puede ser que el último valor
        de esta lista es 0. Eso se debe a que cuando se analice el último
        comando de la lista, no existe posibilidad de compararlo con
        el siguiente comando recibido, el cual pertenece a otra lista
        no disponible en esta función'''
        comando=np.array(data)
        tiempo=np.array(t)
        print(f"Comando:{comando}")
        n_comandos = []
        l_comandos =[]
        d_comandos = []
        lista_comandos = [0,3,5,9,6,10,12,17,15]
        for c in lista_comandos:
            pos = np.where(comando==c)[0]
            #print(f"tiempo:{tiempo[pos]},pos:{pos}")
            if len(pos)>0:
                l_comandos.append(c)
                n_comandos.append(len(pos))
                d_=0  
                for npos in pos:
                    if npos!=(len(comando)-1):
                        d_=d_ + tiempo[npos+1]-tiempo[npos]
                    else:
                        d_=d_+tiempo[-1]-tiempo[npos]
                    #print(tiempo(pos))
                d_comandos.append(d_)
                                
        return l_comandos,n_comandos,d_comandos
        #return jerkl,jerkg
        #print((a[1:]+b[1:])/2*dt)
        #return jerk


    def main(self,folder_path, fases, fichero='Comandos.csv', tactil=False, dibujar=False):    
        if folder_path:
            if tactil:
                file_command = folder_path +'op_manual_asistida.csv'
            else:
                file_command = folder_path +'jBnode.csv'
            #print(file_l)
#            if 'logger' in folder_path:
            df_command = pd.read_csv(file_command,sep=';',encoding='utf-8-sig',header=None)
            #print(df_command.head())    
            for f in np.arange(len(fases)):
                ent = fases[f][1:3]
                pos=df_command[df_command.iloc[:, 0].between(ent[0], ent[1])]
                print(f"Fase:{f},pos:{pos}")
                try:
                    l_comandos,n_comandos,d_comandos=self.calcula_comandos(pos.iloc[:,2],pos.iloc[:,0])
                    #self.comandos_value.append(len(self.comandos))
                    self.comandos_list.append([fases[f][0],l_comandos,n_comandos,d_comandos])
                except:
                    print(f"La fase: {f} no se ha podido ejecutar")
                    self.comandos_list.append([fases[f][0],[],[0],[]])
                    pass
            
            # if len(fases)>1:
            #     pos_r=df_r[df_r.iloc[:,0].between(fases[0][1],fases[-1][2])]   # cambiar 1 por 2 si se quieren visualizar todos los datos del Hall
            #     pos_l=df_l[df_l.iloc[:,0].between(fases[0][1],fases[-1][2])]
            #     self.jerk_value,self.rt=self.calcula_jerk(pos_l.iloc[:,2],pos_r.iloc[:,2],pos_l.iloc[:,0],pos_r.iloc[:,0],dibujar=dibujar)
            # if dibujar:
            #     plt.plot(np.abs(self.jerk_value))
            #     plt.title('')
            #     plt.ylabel('Jerk')
            #     plt.xlabel('Sample')
            #     plt.show()
            do = pd.DataFrame(self.comandos_list, columns=["fase", "Commands", "Lengths", "Time"])
            df_largo = do.explode(["Commands", "Lengths", "Time"], ignore_index=True)
            
            df_largo.to_csv(folder_path+fichero, index=False)
            
            print('***********************')
        else:
            print("No se seleccionó ningún archivo")

            
#if __name__=='__main__':
#    con = comfort()
#    directorio = 'C:/Users/alber/Documents/GitHub/SillaSamu/Postprocessing/samuchair_bag/USUARIO1_0_2_2026_06_15-09_15_59/logger/'
#    fases=[[0, 1781507796.2417665, 1781507809.2409952, 12.999228715896606], 
#           [1, 1781507826.2412388, 1781507844.7425234, 18.5012845993042], 
#           [2, 1781507853.7417424, 1781507862.741225, 8.99948263168335], 
#           [3, 1781507866.2417548, 1781507884.2412417, 17.999486923217773], 
#           [4, 1781507888.2413, 1781507906.7412827, 18.499982595443726]
#        ]
#    con.main(directorio,fases)