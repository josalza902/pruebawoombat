import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ----------------------------------------------------------------------
# FUNCIÓN DE CÁLCULO
# ----------------------------------------------------------------------

def calcular_totales_por_categoria(df: pd.DataFrame, columna_agrupar: str) -> pd.DataFrame:
    """
    Agrupa el DataFrame por una columna específica y calcula la suma de
    'validos', 'rechazados' y el 'total' de transacciones.

    Args:
        df (pd.DataFrame): El DataFrame principal con los datos cargados.
        columna_agrupar (str): La columna por la cual agrupar los cálculos 
                               (ej: 'entidad', 'sector').

    Returns:
        pd.DataFrame: DataFrame resumido con los totales por categoría.
    """
    
    # Asegurarse de que las columnas de conteo sean de tipo numérico
    # Usamos .copy() para evitar advertencias de SettingWithCopyWarning
    df_temp = df.copy() 
    df_temp['validos'] = pd.to_numeric(df_temp['validos'], errors='coerce')
    df_temp['rechazados'] = pd.to_numeric(df_temp['rechazados'], errors='coerce')
    
    # Agrupar, sumar y calcular el total
    df_agrupado = df_temp.groupby(columna_agrupar)[['validos', 'rechazados']].sum()
    df_agrupado['total'] = df_agrupado['validos'] + df_agrupado['rechazados']
    
    return df_agrupado

# ----------------------------------------------------------------------
# CONFIGURACIÓN Y CARGA DE DATOS
# ----------------------------------------------------------------------
nombre_archivo = 'datospruebaWoombat.csv'
nombres_finales = ['entidad', 'sector', 'fecha', 'validos', 'rechazados']

try:
    # 1. CARGA DE DATOS USANDO REGEX para el separador anómalo
    df = pd.read_csv(nombre_archivo, 
                     sep=r',"', 
                     header=None, 
                     engine='python', 
                     encoding='utf-8',
                     skiprows=1) 

    # 2. ASIGNACIÓN DE NOMBRES Y LIMPIEZA DE CELDAS
    df.columns = nombres_finales 
    df = df.apply(lambda x: x.astype(str).str.strip().str.strip('"').str.strip() if x.dtype == "object" else x)

    # 3. CONVERSIÓN DE TIPOS DE DATOS
    df['validos'] = pd.to_numeric(df['validos'], errors='coerce')
    df['rechazados'] = pd.to_numeric(df['rechazados'], errors='coerce')
    
    # 4. EXTRACCIÓN Y ORDENAMIENTO DE LA ENTIDAD (FIX DE MÚLTIPLES DÍGITOS)
    df['entidad_temp'] = df['entidad'].str.extract(r' (\d+)')
    df['entidad_temp'] = pd.to_numeric(df['entidad_temp'], errors='coerce')
    df.sort_values(by='entidad_temp', ascending=True, inplace=True)
    
    # ----------------------------------------------------------------------
    # USO DE LA FUNCIÓN Y VISUALIZACIÓN
    # ----------------------------------------------------------------------
    
    print("\n--- ¡DataFrame Cargado y Listo! ---")
    print("Primeras 5 entidades ordenadas:")
    print(df[['entidad_temp', 'entidad', 'sector']].head())
    
    # 5. LLAMADA A LA FUNCIÓN (Calculamos totales por 'sector')
    totales_sector = calcular_totales_por_categoria(df, 'sector')
    
    print("\n--- Totales Calculados por Sector ---")
    print(totales_sector)

    # 6. CREAR EL GRÁFICO DE TORTA
    datos_grafico = totales_sector['total']
    
    plt.figure(figsize=(10, 8))
    plt.pie(
        datos_grafico, 
        labels = datos_grafico.index, # type: ignore
        autopct='%1.1f%%',         
        startangle=90,             
        wedgeprops={'edgecolor': 'black'}
    )
    plt.title('Distribución Total de Transacciones por Sector')
    plt.axis('equal') 
    plt.show()

    datos_grafico_validos = totales_sector['validos']
    plt.figure(figsize=(10, 8)) 
    plt.pie(
    datos_grafico_validos, 
    labels = datos_grafico_validos.index, # type: ignore
    autopct='%1.1f%%',                  
    startangle=90,                      
    wedgeprops={'edgecolor': 'black'}
    )
    
    plt.title('Distribución de Transacciones VÁLIDAS por Sector')
    plt.axis('equal') 
    plt.show()
    
    datos_grafico_rechazados = totales_sector['rechazados']
    plt.figure(figsize=(10, 8)) 
    plt.pie(
    datos_grafico_validos, 
    labels = datos_grafico_validos.index, # type: ignore
    autopct='%1.1f%%',                  
    startangle=90,                      
    wedgeprops={'edgecolor': 'black'}
    )
    
    plt.title('Distribución de Transacciones rechazados por Sector')
    plt.axis('equal') 
    plt.show()
    
    sector_con_mas_rechazados = totales_sector['rechazados'].idxmax()
    max_rechazados = totales_sector['rechazados'].max()
    print("\n--- SECTOR CON MÁS TRANSACCIONES RECHAZADAS ---")
    print(f"Sector: {sector_con_mas_rechazados}")
    print(f"Total de Rechazados: {max_rechazados:,}")
except Exception as e:
        print(f"Ocurrió un error en el procesamiento: {e}")