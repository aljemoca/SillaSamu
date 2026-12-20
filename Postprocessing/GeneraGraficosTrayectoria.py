import os
import numpy as  np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import bootstrap
import comfort as com
from scipy.stats import gaussian_kde




def generar_tabla_latex(
    conteos,
    filas_labels=None,
    cols_labels=None,
    decimales=1,
    cero_como_guion=True,
):
    n_filas = len(conteos)
    n_cols = len(conteos[0])

    if filas_labels is None:
        filas_labels = [f"S{i+1}" for i in range(n_filas)]
    if cols_labels is None:
        cols_labels = [f"Col {j+1}" for j in range(n_cols)]

    alineacion = "C" + "C" * n_cols
    lineas = [
        r"\begin{table}[H]",
        r"\centering",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{4pt}",
        r"\caption{Results across all participants and segments: count (percentage of time). Columns correspond to joystick commands (see Figure \ref{fig:jom}) and rows to tested segments.}",
        r"\label{tab:resultados_combinados}",
        f"\\begin{{tabularx}}{{\\textwidth}}{{{alineacion}}}",
        r"\toprule",
        " & ".join([""] + [f"\\textbf{{{c}}}" for c in cols_labels]) + r" \\",
        r"\midrule",
    ]

    for i in range(n_filas):
        celdas = [f"\\textbf{{{filas_labels[i]}}}"]
        for j in range(n_cols):
            c = conteos[i][j]
            if cero_como_guion and c == 0  == 0:
                celdas.append("--")
            else:
                celdas.append(f"{c}")
        lineas.append(" & ".join(celdas) + r" \\[4pt]")

    lineas.extend([
        r"\bottomrule",
        r"\end{tabularx}",
        r"\end{table}",
    ])
    return "\n".join(lineas)


def calcula_p(data):
    res = bootstrap(
        (data,),
        statistic=np.mean,          # Puedes cambiar a np.median
        n_resamples=9999,
        confidence_level=0.95,
        method="BCa",               # O "percentile" si BCa da problemas con n muy pequeño
        random_state=42,
    )
    print(f"Media: {data.mean():.3f}")
    print(f"IC 95% bootstrap: [{res.confidence_interval.low:.3f}, {res.confidence_interval.high:.3f}]")
    dist = res.bootstrap_distribution
    p= 2 * min(
        (np.sum(dist <= 0) + 1) / (len(dist) + 1),
        (np.sum(dist >= 0) + 1) / (len(dist) + 1),
    )
    return p

def procesar():

    modo={
        0:"Manual",
        1:"Joystick"
    }

    fases={
        0: "Move Backward",
        1: "Move forward",
        2: "Turn right forward",
        3: "Turn right backward",
        4: "Turn left forward",
        5: "Turn left backward",
        6: "Ascend incline",
        10: "Descend incline",
        7: "Enter room",
        8: "Getting out backward",
        9: "180 turn"
    }

    df = pd.read_csv('trayectoria.csv',sep=',',encoding='cp1252')
    df['Modo'] = df['Modo'].map(modo)
    df = df.sort_values(by="Sujeto")
    df['Fase']=df['Fase'].map(fases)
    print(df.head())

    
    N = len(set(df['Sujeto']))
    #print(f"N = {N}")

    p= df[["Modo","Fase","Duracion","NED"]]
    df["Duracion"] = pd.to_numeric(df["Duracion"], errors="coerce")


    sel_variable='Duracion' # poner 'Duracion' o 'NED'
    nombre_fichero_eps = 'boxplot_manual_vs_joystick.eps'
    # Logical circuit order (swap with sorted(df["Fase"].unique()) if you want strict A-Z)
    orden_fases = [
        "Move forward",
        "Move Backward",
        "Turn right forward",
        "Turn right backward",
        "Turn left forward",
        "Turn left backward",
        "Ascend incline",
        "Descend incline",
        "Enter room",
        "Getting out backward",
        "180 turn",
    ]
    # Include any unexpected phase labels at the end just in case
    for f in p["Fase"].unique():
        if f not in orden_fases:
            orden_fases.append(f)

    pvalue = []
    for f in orden_fases:
        durm=p.loc[(p["Fase"]==f) & (p["Modo"]=='Manual'),sel_variable].dropna().to_numpy()
        durj=p.loc[(p["Fase"]==f) & (p["Modo"]=='Joystick'),sel_variable].dropna().to_numpy()
        difdur = durj-durm
        print(difdur)
        try:
            pvalue.append(calcula_p(difdur))
        except:
            pass

    print(f"Pvalues:{pvalue}")
    print("------------------")
    posiciones = np.arange(len(orden_fases))
    ancho = 0.36



    datos_manual = [
        p.loc[(p["Fase"] == f) & (p["Modo"] == "Manual"), sel_variable].dropna().to_numpy()
        for f in orden_fases
    ]
    datos_joystick = [
        p.loc[(p["Fase"] == f) & (p["Modo"] == "Joystick"), sel_variable].dropna().to_numpy()
        for f in orden_fases
    ]

    fig, ax = plt.subplots(figsize=(13, 8))

    bp_man = ax.boxplot(
        datos_manual,
        positions=posiciones - ancho / 2,
        widths=ancho,
        patch_artist=True,
        boxprops=dict(facecolor="#bee3f8", edgecolor="#2b6cb0", linewidth=1.2),
        medianprops=dict(color="#1a365d", linewidth=1.8),
        whiskerprops=dict(color="#2b6cb0"),
        capprops=dict(color="#2b6cb0"),
        flierprops=dict(marker="o", markersize=4, markerfacecolor="#2b6cb0", alpha=0.6),
    )

    bp_joy = ax.boxplot(
        datos_joystick,
        positions=posiciones + ancho / 2,
        widths=ancho,
        patch_artist=True,
        boxprops=dict(facecolor="#fed7d7", edgecolor="#c53030", linewidth=1.2),
        medianprops=dict(color="#742a2a", linewidth=1.8),
        whiskerprops=dict(color="#c53030"),
        capprops=dict(color="#c53030"),
        flierprops=dict(marker="o", markersize=4, markerfacecolor="#c53030", alpha=0.6),
    )

    # Overlay individual observations with slight horizontal jitter
    rng = np.random.default_rng(42)
    for k in range(len(orden_fases)):
        if len(datos_manual[k]) > 0:
            jit_m = rng.uniform(-0.08, 0.08, size=len(datos_manual[k]))
            ax.scatter(
                np.full(len(datos_manual[k]), posiciones[k] - ancho / 2) + jit_m,
                datos_manual[k],
                color="#1a365d",
                s=18,
                alpha=0.75,
                zorder=3,
            )
        if len(datos_joystick[k]) > 0:
            jit_j = rng.uniform(-0.08, 0.08, size=len(datos_joystick[k]))
            ax.scatter(
                np.full(len(datos_joystick[k]), posiciones[k] + ancho / 2) + jit_j,
                datos_joystick[k],
                color="#742a2a",
                s=18,
                alpha=0.75,
                zorder=3,
            )

    ax.set_xticks(posiciones)
    ax.set_xticklabels(orden_fases, rotation=25, ha="right")
    ax.set_xlabel("Segment")
    #ax.set_ylabel("Duration (s)")
    ax.set_ylabel("Duration")
    ax.set_title("Duration by segment: Manual vs. Joystick")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend([bp_man["boxes"][0], bp_joy["boxes"][0]], ["Manual", "Joystick"], loc="upper left")

    plt.tight_layout()
    
    fig.savefig(
        nombre_fichero_eps,
        format="eps",
        bbox_inches="tight",
        )
    plt.show()
    return

def representa_posicion(left,right,dibujar=False):
    '''
    Supongamos el plano (x,y). La coordenada y representa el avance.
    Los datos del hall representan, a falta de escala, el avance
    de la parte derecha e izquierda de la silla. La coordenada x
    se toma como la diferencia de ambas, mientras que la y el promedio
    '''
    Npulsos = 550  #Número de pulsos asociados a una vuelta completa
    R = 15.5   #Radio de la rueda en cm
    k = 2*np.pi*R  / Npulsos   #Constante de conversión de pulsos a cm 
    D = 55   #Distancia entre ruedas
    rt = 0   #Longitud recorrida en cm
    
    left_cm = left*k
    right_cm = right*k
    l =(left_cm+right_cm)/2 
    rt = np.sum(np.abs(l))   #Es importante que sea en valor absoluto
    angulo = np.cumsum(np.arctan((-right_cm+left_cm)/D))  #Ajustar la constante
    dx=l*np.sin(angulo)
    dy=l*np.cos(angulo)
    #x,y = dx,dy
    x,y = np.cumsum(dx),np.cumsum(dy)
    #if min(y)<0:
    #    y = y-min(y)
      
    if dibujar:
        plt.plot(x,y)
        plt.title('Trajectory')
        plt.xlabel(' x (cm)')
        plt.ylabel(' y (cm)')
        plt.grid(visible=True)
        #if np.abs(max(x))<50:
        #    plt.xlim(-100,100)
        plt.show()
        
      
     
        
    return x,y,rt



def genera_tramos():
    fases_name={
            0: "Move Backward",
            1: "Move forward",
            2: "Turn right forward",
            3: "Turn right backward",
            4: "Turn left forward",
            5: "Turn left backward",
            6: "Ascend incline",
            10: "Descend incline",
            7: "Enter room",
            8: "Getting out backward",
            9: "180 turn"
        }
    
    lista_ficheros = [['ALBERTO_0_0_2026_12_01-10_14_14','ALEX_0_0_2026_11_24-12_11_26',
                             'JARAMILLO_0_0_2026_12_01-11_14_22','SILVIA_0_0_2026_12_04-11_17_51',
                             'FELIX_0_0_2026_12_01-12_05_23'],
                      ['ALBERTO_0_1_2026_12_01-10_20_18','ALEX_0_1_2026_11_24-12_16_38',
                             'JARAMILLO_0_1_2026_12_01-11_26_56','SILVIA_0_1_2026_12_04-11_22_17',
                             'FELIX_0_1_2026_12_01-12_09_13']]

    resultados = pd.read_csv('trayectoria.csv',sep=',',encoding='cp1252')
    #print(resultados.head())

    for fase in [1,0,2,3,4,5,6,10,7,8]:
        print(f"Fase:{fase}")
        trayectorias2 = []
        for modo in np.arange(2):
            print(f"Modo: {modo}")
        #for fase in [1,0,2,3,4,5,6,10,7,8,9]:
        #for fase in [1,0,2,3,4,5]:
            trayectorias=[]
            for n in np.arange(5):
                fi_raiz = ".\\samuchair_bag\\"+lista_ficheros[modo][n]+"\\logger\\"
                fi_lh = fi_raiz+'left_wheel_steps.csv'
                fi_rh = fi_raiz+'right_wheel_steps.csv'
                sujeto = 'S'+str(n+1)
                print(f"Sujeto:{sujeto}")
                df = resultados[["Tini","Tfinal"]][ (resultados["Sujeto"]== sujeto) &(resultados["Modo"]==modo)  &(resultados["Fase"]==fase)].to_numpy()
                df_r = pd.read_csv(fi_rh,sep=';',encoding='utf-8-sig',header=None)
                df_l = pd.read_csv(fi_lh,sep=';',encoding='utf-8-sig',header=None)

                data_r_seg= df_r[2][ (df_r[0]>= df[0][0]) & (df_r[0]<= df[0][1])  ]    
                data_l_seg= df_l[2][ (df_l[0]>= df[0][0]) & (df_l[0]<= df[0][1])  ]    

                #print(data_l_seg)  
                x,y,_=representa_posicion(data_l_seg,data_r_seg,dibujar=False)
                trayectorias.append( np.column_stack([x,y]) )
#            print(trayectorias)
            trayectorias2.append(trayectorias)
        print(trayectorias2)
        n_points=200
        trajs_manual = trayectorias2[0]
        trajs_joystick  = trayectorias2[1]
        res_m = np.array([resample_by_arclength(t, n_points) for t in trajs_manual])
        res_j = np.array([resample_by_arclength(t, n_points) for t in trajs_joystick])

        mean_m = res_m.mean(axis=0)
        mean_j = res_j.mean(axis=0)

        spread_m = compute_normal_spread(res_m, mean_m)
        spread_j = compute_normal_spread(res_j, mean_j)

        poly_m = normal_band_polygon(mean_m, spread_m)
        poly_j = normal_band_polygon(mean_j, spread_j)

        fig, ax = plt.subplots(figsize=(6.5, 5.5))

        # Trayectorias individuales suaves
        for t in trajs_manual:
            ax.plot(t[:, 0], t[:, 1], color="tab:blue", alpha=0.2, lw=0.8)
        for t in trajs_joystick:
            ax.plot(t[:, 0], t[:, 1], color="tab:orange", alpha=0.2, lw=0.8)

        # Bandas normales y trayectorias medias
        ax.fill(poly_m[:, 0], poly_m[:, 1], color="tab:blue", alpha=0.18, label="Manual (±1 $\sigma$)")
        ax.plot(mean_m[:, 0], mean_m[:, 1], color="tab:blue", lw=2.0, ls="-", label="Mean Manual")

        ax.fill(poly_j[:, 0], poly_j[:, 1], color="tab:orange", alpha=0.18, label="Joystick (±1 $\sigma$)")
        ax.plot(mean_j[:, 0], mean_j[:, 1], color="tab:orange", lw=2.0, ls="--", label="Mean Joystick")

        ax.set_xlabel("X (cm)")
        ax.set_ylabel("Y (cm)")
        #if fase <1:
        #    ax.xlim(-100,100)
        #ax.set_aspect("equal")
        ax.legend(frameon=True)
        ax.grid()
        ax.set_title(fases_name[fase])
        fig.tight_layout()
        plt.show()
            # resampled = np.array([resample_by_arclength(t, n_points=200) for t in trayectorias2[1]])  # (Sujetos, 200, 2)
        # mean_xy = resampled.mean(axis=0)
        # std_xy = resampled.std(axis=0, ddof=1)

        # # Banda simple aproximada usando desviación estándar en X e Y
        # fig, ax = plt.subplots(figsize=(6, 5))
        # ax.plot(mean_xy[:, 0], mean_xy[:, 1], color="blue", lw=2, label="Mean trajectory")
        # ax.fill_betweenx(
        # mean_xy[:, 1],
        # mean_xy[:, 0] - 2*std_xy[:, 0],
        # mean_xy[:, 0] + 2*std_xy[:, 0],
        # color="#2b6cb0",
        # alpha=0.18,
        # label="Variability ($\pm 2$ \sigma)",
        # )
        # for traj in trayectorias:
        #     ax.plot(traj[:, 0], traj[:, 1], color="gray", alpha=0.4, lw=0.8)

        # ax.set_xlabel("X (cm)")
        # ax.set_ylabel("Y (cm)")
        # #ax.set_aspect("equal")
        # ax.legend()
        # plt.tight_layout()
        # plt.show()

        #Estimación de densidad por núcleo (KDE 2D) sobre una malla
        # pts = np.vstack(trayectorias2[0])
        # x, y = pts[:, 0], pts[:, 1]
        # xi, yi = np.mgrid[x.min() : x.max() : 100j, y.min() : y.max() : 100j]
        # kde = gaussian_kde(np.vstack([x, y]))
        # zi = kde(np.vstack([xi.ravel(), yi.ravel()])).reshape(xi.shape)

        # fig, ax = plt.subplots(figsize=(6, 5))
        # cf = ax.contourf(xi, yi, zi, levels=12, cmap="Blues", alpha=0.8)
        # for traj in trayectorias:
        #     ax.plot(traj[:, 0], traj[:, 1], color="black", alpha=0.35, lw=0.9)

        # fig.colorbar(cf, ax=ax, label="Densidad espacial")
        # ax.set_xlabel("X (m)")
        # ax.set_ylabel("Y (m)")
        # ax.set_aspect("equal")
        # plt.show()
    return

def resample_by_arclength(traj, n_points=200):
    diffs = np.diff(traj, axis=0)
    seg_len = np.hypot(diffs[:, 0], diffs[:, 1])
    s = np.concatenate([[0.0], np.cumsum(seg_len)])
    if s[-1] == 0:
        return np.repeat(traj[:1], n_points, axis=0)
    s_norm = s / s[-1]
    s_grid = np.linspace(0.0, 1.0, n_points)
    x_res = np.interp(s_grid, s_norm, traj[:, 0])
    y_res = np.interp(s_grid, s_norm, traj[:, 1])
    return np.column_stack([x_res, y_res])

def normal_band_polygon(mean_xy, half_width):
    """Construye un polígono cerrado de ancho `2 * half_width` normal a `mean_xy`."""
    # Derivada tangente a lo largo de la curva
    dx = np.gradient(mean_xy[:, 0])
    dy = np.gradient(mean_xy[:, 1])
    norm = np.hypot(dx, dy)
    norm = np.where(norm == 0, 1.0, norm)

    # Vector normal unitario (-ty, tx)
    tx, ty = dx / norm, dy / norm
    nx, ny = -ty, tx

    w = np.asarray(half_width, dtype=float)
    if w.ndim == 0:
        w = np.full(len(mean_xy), float(w))

    left = np.column_stack([mean_xy[:, 0] + w * nx, mean_xy[:, 1] + w * ny])
    right = np.column_stack([mean_xy[:, 0] - w * nx, mean_xy[:, 1] - w * ny])

    # Recorrer ida por 'left' y vuelta por 'right' invertido
    poly = np.vstack([left, right[::-1], left[0]])
    return poly


def compute_normal_spread(resampled_trajs, mean_xy):
    """Proyecta la desviación de cada sujeto sobre la normal local en cada muestra."""
    dx = np.gradient(mean_xy[:, 0])
    dy = np.gradient(mean_xy[:, 1])
    norm = np.hypot(dx, dy)
    norm = np.where(norm == 0, 1.0, norm)
    nx, ny = -dy / norm, dx / norm  # shape (N,)

    # diff: (n_sujetos, N, 2)
    diff = resampled_trajs - mean_xy[None, :, :]
    # Desplazamiento escalar a lo largo de la normal local para cada sujeto y punto: (n_sujetos, N)
    proj = diff[:, :, 0] * nx[None, :] + diff[:, :, 1] * ny[None, :]
    return proj.std(axis=0, ddof=1)

'''
    dur_total = []
    ned_total = []
    for nsuj in np.arange(N):
        cad = 'S'+str(nsuj+1)
        dur = []
        ned = []
        for f in [1,0,2,3,4,5,6,10,7,8,9]:   
            p=(df[["Sujeto","Modo","Fase","Duracion","NED"]][(df['Sujeto']==cad) & (df['Fase']==f)])
            #print(p)
            dif = float(p["Duracion"][p["Modo"]=="Joystick"]) - float(p["Duracion"][p["Modo"]=="Manual"])
            #print(dif)
            dur.append( dif )
            dif = float(p["NED"][p["Modo"]=="Joystick"]) - float(p["NED"][p["Modo"]=="Manual"])
            #print(dif)
            ned.append( dif )
        #print(dur)
        #print(ned)
        dur_total.append(dur)
        ned_total.append(ned)
    print(f"Dur: {dur_total}, Ned: {ned_total}")
    return
    print(DeltaNasa)
    DeltaNasa=np.array(DeltaNasa)
    # Envolvemos en una tupla porque scipy.stats.bootstrap espera una muestra por argumento
    res = bootstrap(
        (DeltaNasa,),
        statistic=np.mean,          # Puedes cambiar a np.median
        n_resamples=9999,
        confidence_level=0.95,
        method="BCa",               # O "percentile" si BCa da problemas con n muy pequeño
        random_state=42,
    )
    

    print(f"Media: {DeltaNasa.mean():.3f}")
    print(f"IC 95% bootstrap: [{res.confidence_interval.low:.3f}, {res.confidence_interval.high:.3f}]")

    dist = res.bootstrap_distribution
    fig, ax = plt.subplots(figsize=(7,6))

    # Histograma de la distribución remuestreada
    ax.hist(
        dist,
        bins=20,
        color="#2b6cb0",
        edgecolor="white",
        linewidth=0.7,
        alpha=0.8,
        label="Remuestreos bootstrap",
    )
    plt.show()

    print(df.head())
    data = df.to_numpy()
    data = data[:,1:]
    tabla_tex = generar_tabla_latex(
            data,
            cols_labels=[f"{i}" for i in ['Subject','Mode','Mental','Physical','Temporal','Performance','Effort','Frustation', 'Global']],
            filas_labels=[f"{j}" for j in ['S1','S1','S2','S2','S3','S3','S4','S4','S5','S5']],
            decimales=1,
            cero_como_guion=False,
        )
    # Opcional: guardar directamente en un archivo .tex
    with open("tabla_nasa.tex", "w", encoding="utf-8") as f:
        f.write(tabla_tex)
    

'''



if __name__ == '__main__':
    procesar()
    genera_tramos()