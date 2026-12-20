import numpy as np
from scipy.signal import savgol_filter
import pandas as pd
import matplotlib.pyplot as plt



'''
Para analizar la latencia, nos fijamos solo en el segmento de movimiento
al inicio de cada fase

HAY QUE REVISAR ESTE FICHERO PARA TÁCTILES'''


class latencia:

    def __init__(self):
        self.latencia_list=[]
        self.latencia_avg=0
        self.latencia_std=0
 
    def leerDatos(self):
        self.latencia_avg=np.mean(self.latencia_list,0)
        self.latencia_std=np.std(self.latencia_list,0)
        #print(self.latencia_list)
        return self.latencia_list,self.latencia_avg,self.latencia_std
       



    def calcula_latencia(self,com,left,right,dibujar=False):
        ''''''
        comando =com.iloc[:,1].to_numpy()
        tiempo=com.iloc[:,0].to_numpy()
        hall_l = left.to_numpy()
        hall_r = right.to_numpy()
        latency = 0

        #print(f"Comando:{comando}")
        try:
            pos = np.where(comando!=0)[0][0]  #Esta es la posición temporal del primer comando distinto de cero
            print(f"Posicion del primer comando: {pos}")
            t0=tiempo[pos]
            pos_tl = np.where((np.abs(hall_l[:,1])>0) )[0][0]
            tl = hall_l[pos_tl,0]
            pos_tr = np.where( np.abs(hall_r[:,0])>t0)[0][0]
            tr = hall_l[pos_tr,0]
            latency = min(max(tl-t0,0),max(tr-t0,0))
            print(f"t0:{t0}, HALL_L:{tl}, HALL_R:{tr},LATENCIA: {latency}")
        except:
            pass
        
        return latency        
        


    def main(self,folder_path, fases, fichero='Latencias.csv',tactil=False, dibujar=False):    
        if folder_path:
            if tactil:
                 file_command = folder_path +'op_manual_asistida.csv'
            else:
                 file_command = folder_path +'jBnode.csv'
    #        file_command = folder_path +'op_manual_asistida.csv'
            file_r = folder_path +'right_wheel_steps.csv'
            file_l = folder_path +'left_wheel_steps.csv'
            #print(file_l)
#            if 'logger' in folder_path:
            df_command = pd.read_csv(file_command,sep=';',encoding='utf-8-sig',header=None)
            df_r = pd.read_csv(file_r,sep=';',encoding='utf-8-sig',header=None)
            df_l = pd.read_csv(file_l,sep=';',encoding='utf-8-sig',header=None)
      
            #print(df_command.head())    
            for f in np.arange(len(fases)):
                ent = fases[f][1:3]
                pos=df_command[df_command.iloc[:, 0].between(ent[0], ent[1])]
                pos_hl=df_l[df_l.iloc[:,0].between(ent[0],ent[1])]
                pos_hr=df_r[df_r.iloc[:,0].between(ent[0],ent[1])]
                #print(f"Fase:{f},pos:{pos[0]}")
                d=self.calcula_latencia(pos.iloc[:,[0,2]], pos_hl.iloc[:,[0,2]], pos_hr.iloc[:,[0,2]])
                self.latencia_list.append([fases[f][0],d])
                # try:
                #     d=self.calcula_latencia(pos.iloc[:,[0,2]], pos_hl.iloc[:,[0,2]], pos_hr.iloc[:,[0,2]])
                #     self.latencia_list.append([f,d])
                # except:
                #     print(f"La fase: {f} no se ha podido ejecutar")
                #     self.latencia_list.append([f,[]])
                #     pass
            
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
            do = pd.DataFrame(self.latencia_list, columns=["fase", "Latencia"])
           
            do.to_csv(folder_path+fichero, index=False)
            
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