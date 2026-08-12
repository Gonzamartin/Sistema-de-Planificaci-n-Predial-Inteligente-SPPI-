# Sistema de Planificación Predial Inteligente (SPPI) - Manejo de Suelo y Agua

El **SPPI** es una plataforma analítica y geoespacial escrita en Python, diseñada para la ingeniería rural y la gestión sustentable de establecimientos agropecuarios en la Provincia de Córdoba, Argentina. El sistema automatiza el procesamiento edáfico, hidrológico y topográfico bajo los lineamientos del programa analítico oficial y el marco regulatorio de los organismos de control provincial.

---

## 🚀 Funcionalidades Principales

*   **Módulo de Suelos:** Clasificación paramétrica del Índice de Productividad (Ip) según criterios de INTA y auditoría automática de degradación química (Sodicidad por umbral de PSI ≥ 15%).
*   **Planificación Hídrica:** Predicción de la evapotranspiración real (ETc) mediante el método de Blaney-Criddle (FAO), cálculo de la Lámina de Agua Útil (LAU) y validación de concesiones de riego bajo la **Ley de Aguas de Córdoba (Ley N° 5589)** ante la APRHI.
*   **Ingeniería de Conservación:** Estimación de caudales pico de escurrimiento superficial (Método de Cook / Racional) y dimensionamiento optimizado de secciones transversales de terrazas mediante la ecuación hidráulica de **Chezy-Manning**, con un motor iterativo de control de erosión en suelos loéssicos.
*   **Mapeo Automatizado:** Intersección espacial interactiva con el servidor **WFS de IDECOR** para la extracción de unidades cartográficas, capacidad de uso e interpolación geométrica de curvas de nivel de proyecto.

---

## 🛠️ Requisitos e Instalación Local

### 1. Clonar o descargar el proyecto
Asegúrate de tener instalada una versión de **Python 3.9 o superior** en tu sistema operativo.

### 2. Instalar dependencias esenciales
Abre la terminal o el Símbolo del Sistema (CMD) en la carpeta del proyecto y ejecuta el siguiente comando para instalar todas las librerías geoespaciales requeridas:

```bash
pip install -r requirements.txt
```

---

## 🏃‍♂️ Guía de Uso Rápido

1.  **Preparar el mapa del predio:** Exporta el límite de tu campo de estudio desde Google Earth en formato **KML**.
2.  **Renombrar y Ubicar:** Guarda el archivo en la misma carpeta del script con el nombre exacto de `mi_campo.kml`.
3.  **Ejecutar el software:** Corre el programa desde tu terminal utilizando el intérprete de Python:
    ```bash
    python sppi_local.py
    ```

---

## 📥 Entregables Generados de Forma Automática

Al finalizar la ejecución, el sistema creará de manera directa en tu disco duro los siguientes archivos listos para auditorías periciales:

*   `Mapa_Interactivo_Local.html`: Plano predial digital con curvas de nivel e información edáfica desplegable (apto para abrir en cualquier navegador web).
*   `Planilla_Tecnica_Local.csv`: Matriz técnica estructurada y acotada con separador de punto y coma (`;`), optimizada para Microsoft Excel en español.
*   `Memoria_Descriptiva_Local.txt` *(opcional)*: Reporte pericial formal con justificación metodológica y firma digital pericial adaptada para las mesas de entrada institucionales.

---

## ⚖️ Fuentes y Marco Regulatorio Citado
*   **Cartografía de Suelos:** Mapas oficiales de la Provincia de Córdoba vía IDECOR (*suelos:cartografia_suelos*).
*   **Modelos Hidrológicos:** Fórmulas estandarizadas de la FAO, el INTA y el USDA (Curvas de Cook).
*   **Marco Jurídico:** Ley Provincial N° 5589/73 - Código de Aguas de la Provincia de Córdoba (APRHI).

---
*Desarrollado como prototipo funcional de Ingeniería Rural y Conservación de Suelos.*
