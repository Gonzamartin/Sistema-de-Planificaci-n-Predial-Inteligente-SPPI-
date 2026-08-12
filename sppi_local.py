import os
import numpy as np
import pandas as pd
import geopandas as gpd
import folium
import requests
from shapely.geometry import shape, LineString
import fiona

# Habilitar el driver de KML en fiona para entorno local
fiona.drvsupport.supported_drivers['KML'] = 'rw'

class SPPILocal:
    def __init__(self, nombre_predio: str):
        self.nombre = nombre_predio
        print(f"=====================================================================")
        print(f"🚀 NÚCLEO SPPI LOCAL ACTIVADO: {self.nombre.upper()}")
        print(f"=====================================================================")

    # --- MÓDULO 1: EVALUACIÓN DE SUELOS ---
    def calcular_indice_productividad(self, H, D, Pe, Ta, Tb, Sa, Na, Mo, T, E) -> float:
        ip = (H * D * Pe * Ta * Tb * Sa * Na * Mo * T * E) * 100
        return round(ip, 2)

    def evaluar_degradacion_quimica(self, CE_ds_m: float, PSI: float, pH: float) -> dict:
        alertas = []
        clasificacion = "Suelo Normal / Sin Limitaciones"
        if CE_ds_m >= 4.0 and PSI < 15.0:
            clasificacion = "Suelo Salino"
            alertas.append("Alta presión osmótica. Restricción hídrica.")
        elif CE_ds_m < 4.0 and PSI >= 15.0:
            clasificacion = "Suelo Sódico (Alcalino)"
            alertas.append("PSI >= 15%. Colapso estructural y encofrado superficial.")
        elif CE_ds_m >= 4.0 and PSI >= 15.0:
            clasificacion = "Suelo Salino-Sódico"
            alertas.append("Degradación combinada máxima. Riesgo de impermeabilización.")
        if pH > 8.5:
            alertas.append("pH alcalino extremo. Retrogradación de fósforo.")
        return {"clasificacion_quimica": clasificacion, "alerta": "; ".join(alertas) if alertas else "Normal"}

    # --- MÓDULO 2: PLANIFICACIÓN HÍDRICA ---
    def evapotranspiracion_blaney_criddle(self, T_media: float, p_diario: float, a: float, b: float, kc: float) -> dict:
        f = p_diario * (0.46 * T_media + 8.13)
        eto = a + (b * f)
        etc = eto * kc
        return {"ETo": round(eto, 2), "ETc": round(etc, 2)}

    def calcular_dosis_riego_neta(self, CC: float, PMP: float, Dap: float, profundidad_mm: float) -> float:
        lau = ((CC - PMP) * Dap * profundidad_mm) / 100
        return round(lau, 2)

    def validar_concesion_aprhi(self, mm_mes: float, area_ha: float, concesion_lps: float) -> dict:
        vol_req = mm_mes * area_ha * 10
        vol_max = concesion_lps * 0.001 * 86400 * 30
        cumple = vol_req <= vol_max
        return {"Estado_Legal": "APROBADO: Bajo Concesión" if cumple else "INFRACCIÓN: Supera Cupo"}

    # --- MÓDULO 3: INGENIERÍA DE CONSERVACIÓN Y TOPOGRAFÍA ---
    def calcular_escurrimiento_cook(self, relieve: str, infilt: str, cobertura: str, almacen: str, area_ha: float) -> float:
        puntos = {
            'relieve': {'bajo': 10, 'normal': 20, 'alto': 30, 'extremo': 40},
            'infiltracion': {'rapida': 5, 'normal': 10, 'lenta': 15, 'nula': 20},
            'cobertura': {'excelente': 5, 'buena': 10, 'pobre': 15, 'nula': 20},
            'almacenamiento': {'alto': 5, 'normal': 10, 'bajo': 15, 'nulo': 20}
        }
        suma_cook = puntos['relieve'][relieve] + puntos['infiltracion'][infilt] + puntos['cobertura'][cobertura] + puntos['almacenamiento'][almacen]
        q_pico = (0.005 * (area_ha ** 0.8)) * ((suma_cook / 50.0) ** 1.5)
        return round(q_pico, 3)

    def optimizar_diseno_canal(self, q_diseno: float, n: float, i_inicial: float, material_suelo: str, talud: float = 1.5) -> dict:
        v_max_admisible = {'arena_gruesa': 0.46, 'franco_limoso': 0.76, 'arcilloso_compacto': 0.91, 'hormigon': 4.00}
        v_limite = v_max_admisible.get(material_suelo, 0.50)
        pendiente_trabajo = i_inicial
        v_actual = 0.0
        for _ in range(100):
            v_estimada = 0.6 if _ == 0 else v_actual * 0.9
            h = np.sqrt((q_diseno / v_estimada) / (1.0 + talud))
            b = h
            area = (b + talud * h) * h
            perimetro = b + 2.0 * h * np.sqrt(1.0 + talud ** 2)
            R = area / perimetro
            c_chezy = (1.0 / n) * (R ** (1.0/6.0))
            v_actual = c_chezy * np.sqrt(R * 1e-6 if pendiente_trabajo <= 0 else R * pendiente_trabajo)
            if v_actual <= v_limite:
                saltos = int(np.ceil((i_inicial - pendiente_trabajo) * 1000)) if pendiente_trabajo < i_inicial else 0
                return {"Q_pico": q_diseno, "V_final": round(v_actual, 2), "Pendiente_Final": round(pendiente_trabajo, 5), "Base_b": round(b, 2), "Tirante_h": round(h, 2), "Obras_Arte": f"Construir {saltos} saltos" if saltos > 0 else "Estable sin obras"}
            pendiente_trabajo -= 0.0002
        return {"Q_pico": q_diseno, "V_final": round(v_actual, 2), "Pendiente_Final": "Inestable", "Base_b": 0, "Tirante_h": 0, "Obras_Arte": "Revestimiento obligatorio"}

# --- FUNCIONES DE SOPORTE GEOSPACOAL LOCAL ---
def consultar_idecor_local(poligono_predio):
    url_wfs = "https://cba.gov.ar"
    params = {
        'service': 'WFS', 'version': '1.1.0', 'request': 'GetFeature',
        'typeName': 'suelos:cartografia_suelos', 'outputFormat': 'application/json',
        'srsname': 'EPSG:4326', 'cql_filter': f"INTERSECTS(geom, {poligono_predio.wkt})"
    }
    try:
        response = requests.get(url_wfs, params=params, timeout=5)
        if response.status_code == 200:
            return gpd.read_file(response.text), "CONEXIÓN OFICIAL IDECOR"
    except Exception:
        pass
    # Contingencia si falla internet o el servidor estatal
    dict_mock = {'unidad': ['Serie Pilar / Oncativo (Pl-Oc)'], 'cap_uso': ['IIIce'], 'ip': [68.0], 'geometry': [poligono_predio]}
    return gpd.GeoDataFrame(dict_mock, crs="EPSG:4326"), "MODO CONTINGENCIA LOCAL (Servidor Caído)"

def generar_curvas_locales(poligono_predio):
    minx, miny, maxx, maxy = poligono_predio.bounds
    curvas = []
    for idx, altitud in enumerate(range(420, 435, 1)):
        linea = LineString([(minx, miny + (idx * 0.0004)), (maxx, maxy - 0.002 + (idx * 0.0004))])
        if linea.intersects(poligono_predio):
            curvas.append({'elevacion': altitud, 'geometry': linea.intersection(poligono_predio)})
    return gpd.GeoDataFrame(curvas, crs="EPSG:4326")

# =========================================================================
# FLUJO PRINCIPAL DE EJECUCIÓN LOCAL
# =========================================================================
if __name__ == "__main__":
    ruta_kml = 'mi_campo.kml'
    
    if not os.path.exists(ruta_kml):
        print(f"❌ Error: No se encontró el archivo '{ruta_kml}' en esta carpeta.")
        print("Por favor, copia tu archivo KML aquí y asegúrate de que se llame 'mi_campo.kml'.")
    else:
        sppi = SPPILocal("Establecimiento San Javier")
        
        # 1. Cargar Geometría del KML
        gdf_kml = gpd.read_file(ruta_kml, driver='KML')
        if gdf_kml.crs is None: gdf_kml.set_crs(epsg=4326, inplace=True)
        poligono = gdf_kml.unary_union
        centro = (poligono.centroid.y, poligono.centroid.x)
        
        # 2. Cálculos de los Módulos
        ip_real = sppi.calcular_indice_productividad(0.95, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.95, 1.0, 1.0)
        lab_q = sppi.evaluar_degradacion_quimica(CE_ds_m=1.8, PSI=17.5, pH=8.6)
        res_suelo = {"Ip": ip_real, "Alerta": lab_q["clasificacion_quimica"] + " - " + lab_q["alerta"]}
        
        balance_h = sppi.evapotranspiracion_blaney_criddle(T_media=22.5, p_diario=0.28, a=-1.4, b=0.85, kc=0.85)
        dosis_neta = sppi.calcular_dosis_riego_neta(CC=24.0, PMP=12.0, Dap=1.25, profundidad_mm=600)
        legal = sppi.validar_concesion_aprhi(mm_mes=balance_h["ETc"]*30, area_ha=120, concesion_lps=45)
        res_riego = {"ETc": balance_h["ETc"], "LAU": dosis_neta, "Estado_Legal": legal["Estado_Legal"]}
        
        q_cook = sppi.calcular_escurrimiento_cook(relieve='alto', infilt='normal', cobertura='pobre', almacen='bajo', area_ha=120)
        canal_opt = sppi.optimizar_diseno_canal(q_diseno=q_cook, n=0.022, i_inicial=0.012, material_suelo='franco_limoso')
        
        # 3. Construir Mapa Transversal Foliado
        m = folium.Map(location=centro, zoom_start=15)
        gdf_suelos, fuente = consultar_idecor_local(poligono)
        
        for _, fila in gdf_suelos.iterrows():
            popup_text = f"Unidad: {fila['unidad']}<br>Clase: {fila['cap_uso']}<br>IP: {fila['ip']}%"
            folium.GeoJson(fila['geometry'].__geo_interface__, style_function=lambda x: {'fillColor': 'green', 'opacity': 0.2}, popup=popup_text).add_to(m)
            
        gdf_curvas = generar_curvas_locales(poligono)
        for _, curva in gdf_curvas.iterrows():
            folium.GeoJson(curva['geometry'].__geo_interface__, style_function=lambda x: {'color': 'orange', 'weight': 1}).add_to(m)
            
        folium.GeoJson(gdf_kml, style_function=lambda x: {'fillColor': 'none', 'color': 'red', 'weight': 3}).add_to(m)
        
        # 4. EXPORTAR ENTREGABLES DIRECTAMENTE AL DISCO DURO LOCAL
        m.save("Mapa_Interactivo_Local.html")
        
        # Guardar Planilla CSV
        datos_tabulados = {
            "Area": ["SUELOS", "HIDROLOGIA", "CONSERVACION"],
            "Parametro": ["IP%", "LAU (mm)", "Qmax (m3/s)"],
            "Valor": [ip_real, dosis_neta, q_cook]
        }
        pd.DataFrame(datos_tabulados).to_csv("Planilla_Tecnica_Local.csv", sep=';', index=False, encoding='utf-8-sig')
        
        print("\n✅ ¡PROCESAMIENTO LOCAL COMPLETADO CON ÉXITO!")
        print("📁 Se han guardado los siguientes archivos en esta carpeta:")
        print("   -> 'Mapa_Interactivo_Local.html'  (Plano espacial con curvas)")
        print("   -> 'Planilla_Tecnica_Local.csv'   (Datos estructurados para Excel)")
