import os
import numpy as  np
import pandas as pd
import matplotlib.pyplot as plt

#comandos = [["Stopped","Move forward","Move backward","Turn right", "Turn left","Turn right forward","Turn left forward","Turn left backward","Turn right forward"],
#            [0,3,5,9,6,10,12,17,15]]
'''Este fichero abre el csv generado por ComandosLatencia y permite generar un fichero latex
que contiene para cada segmento del ensayo, la frecuencia de los comandos mandados y el porcentaje
de tiempo en el que duró cada comando'''

def generar_tabla_latex(
    conteos,
    porcentajes,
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
            p = porcentajes[i][j]
            if cero_como_guion and c == 0 and round(p, decimales) == 0:
                celdas.append("--")
            else:
                celdas.append(f"{c} ({p:.{decimales}f}\\%)")
        lineas.append(" & ".join(celdas) + r" \\[4pt]")

    lineas.extend([
        r"\bottomrule",
        r"\end{tabularx}",
        r"\end{table}",
    ])
    return "\n".join(lineas)


# Ejemplo de uso (puedes personalizar los nombres de filas y columnas)


def add_command_name(df):
    comandos={
        0: "Stopped",
        3: "Move forward",
        5: "Move backward",
        9: "Turn right",
        6: "Turn left",
        10:"Turn right forward",
        12:"Turn left forward",
        17:"Turn left backward",
        15:"Turn right backward"
    }

    df["Com_name"] = df["Comandos"].map(comandos)
    return df

def procesar():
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

    comandos={
        0: "o",
        3: "$\\uparrow$",
        5: "$\\downarrow$",
        9: "$\\rightarrow$",
        6: "$\\leftarrow$",
        10:"$\\nearrow$",
        12:"$\\nwarrow$",
        17:"$\\searrow$",
        15:"$\\swarrow$"
    }


    df = pd.read_csv('ComandosLatencia.csv',sep=',',encoding='utf-8-sig')
    df = add_command_name(df)
    df['Fas_name'] = df["Fase"].map(fases)
    #print(df.head())
    c=[]
    t=[]
    for fase in [1,0,2,3,4,5,6,10,7,8,9]:
        p = df[["Sujeto","Fase","Fas_name","Comandos","Com_name","Fcom","Tcom"]][df["Fase"]==fase]          
        print(p)
        ct=[]
        tt=[]
        for orden in [0,3,5,9,6,10,12,17,15]:
            ct.append(np.sum(p["Fcom"][p["Comandos"]==orden]))
            tt.append(np.sum(p["Tcom"][p["Comandos"]==orden]))
        suma=np.sum(tt)
        porcentaje = [100*x/suma for x in tt]
        print(f"suma:{suma},tt:{porcentaje}")
        c.append(ct)
        t.append(porcentaje)
    print(c)
    print(t)

    tabla_tex = generar_tabla_latex(
        c,
        t,
        filas_labels=[f"{fases[i]}" for i in [1,0,2,3,4,5,6,10,7,8,9]],
        cols_labels=[f"{comandos[j]}" for j in [0,3,5,9,6,10,12,17,15]],
        decimales=1,
        cero_como_guion=True,
    )

    

    # Opcional: guardar directamente en un archivo .tex
    with open("tabla_comandos.tex", "w", encoding="utf-8") as f:
        f.write(tabla_tex)




if __name__ == '__main__':
    procesar()