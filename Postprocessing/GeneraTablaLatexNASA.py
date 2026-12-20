import os
import numpy as  np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import bootstrap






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






def procesar():

    modo={
        0:"Manual",
        1:"Joystick"
    }

    df = pd.read_csv('nasa.csv',sep=',',encoding='utf-8-sig')
    df['Modo'] = df['Modo'].map(modo)
    df = df.sort_values(by="Sujeto")
    print(df.head())

    N = len(set(df['Sujeto']))
    print(f"N = {N}")
    DeltaNasa = []
    for nsuj in np.arange(N):
        cad = 'S'+str(nsuj+1)
        p=np.array(df['NASA'][df['Sujeto']==cad])
        DeltaNasa.append(p[1]-p[0])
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
    

'''    tabla_tex = generar_tabla_latex(
        c,
        t,
        filas_labels=[f"{fases[i]}" for i in [1,0,2,3,4,5,6,10,7,8,9]],
        cols_labels=[f"{comandos[j]}" for j in [0,3,5,9,6,10,12,17,15]],
        decimales=1,
        cero_como_guion=True,
    )

    

    # Opcional: guardar directamente en un archivo .tex
    with open("tabla_NASA.tex", "w", encoding="utf-8") as f:
        f.write(tabla_tex)

'''



if __name__ == '__main__':
    procesar()