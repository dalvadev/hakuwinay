# Análisis de Proyectos Productivos Haku Wiñay / Noa Jayatai - FONCODES

Proyecto de inteligencia de negocios desarrollado en Power BI Project (`.pbip`) para analizar la cobertura territorial, evolución temporal, inversión aprobada y priorización de intervenciones del programa Haku Wiñay / Noa Jayatai de FONCODES/MIDIS.

## Propósito del análisis

El objetivo es transformar datos públicos de proyectos productivos en evidencia útil para la toma de decisiones de gestión pública. El dashboard permite responder:

- Dónde se concentran los proyectos y hogares atendidos.
- Qué departamentos, provincias y distritos presentan mayor cobertura.
- Cómo evoluciona la intervención por corte trimestral.
- Qué territorios requieren seguimiento por pobreza, vulnerabilidad y cobertura relativa.
- Cómo se comporta Huánuco dentro del contexto nacional.

## Indicadores clave del último corte disponible

Último corte analizado: `2026T1`.

| Indicador | Valor |
|---|---:|
| Proyectos productivos | 2,878 |
| Hogares atendidos | 490,745 |
| Monto aprobado | S/ 2,580.3 millones |
| Departamentos intervenidos | 23 |
| Distritos intervenidos | 811 |
| Participación top 5 departamentos | 42.1% de hogares |
| Huánuco | 29,857 hogares, 180 proyectos y 47 distritos |

## Aporte de valor como analista

El proyecto no se limita a mostrar gráficos descriptivos. El modelo diferencia entre cortes trimestrales tipo `snapshot` y lectura de estado actual, evitando dobles conteos. Además, incorpora una dimensión territorial con pobreza, pobreza extrema, vulnerabilidad alimentaria, IDH y coordenadas, lo que permite pasar de un tablero de monitoreo a un instrumento de priorización territorial.

## Estructura del dashboard

- `Inicio`: portada analítica con KPIs principales.
- `Resumen Ejecutivo`: indicadores generales, ranking territorial y composición macroregional.
- `Análisis Territorial`: concentración por provincia y distrito.
- `Análisis Temporal`: evolución por periodo de corte.
- `Priorización`: cruce de cobertura con pobreza y vulnerabilidad.
- `Huánuco`: lectura regional/local.
- `Conclusiones`: hallazgos y recomendaciones.

## Estructura del repositorio

```text
haku-winay/
├─ assets/images/                         # Recursos visuales del dashboard
├─ dataset/                               # CSV trimestrales y ubigeo
├─ docs/
│  ├─ modelo-analitico.md                 # Resumen del modelo
│  └─ trazabilidad-analitica.md           # DAX, Power Query y supuestos
├─ hakuwinay.Report/                      # Definición PBIR del reporte
├─ hakuwinay.SemanticModel/               # Modelo semántico TMDL
├─ tools/
│  ├─ build_report_visuals.py             # Generador de visuales PBIR
│  └─ enhance_final_report.py             # Mejora del informe final DOCX
├─ hakuwinay.pbip                         # Archivo principal Power BI Project
└─ Informe_Final_Proyectos_Productivos_FONCODES.docx
```

## Fuentes principales

- Datos Abiertos - Proyectos Productivos FONCODES: https://www.datosabiertos.gob.pe/dataset/proyectos-productivos-fondo-de-cooperaci%C3%B3n-para-el-desarrollo-social-foncodes
- Portal Haku Wiñay / Noa Jayatai: https://www.foncodes.gob.pe/portal/index.php/haku-winay
- GEO PERÚ WMS referencial: https://espacialg.geoperu.gob.pe/geoserver/geoperu/fondoces_haku_flag/wms?service=WMS&request=GetCapabilities
- Ubigeo distrital usado en el modelo: https://raw.githubusercontent.com/jmcastagnetto/ubigeo-peru-aumentado/main/ubigeo_distrito.csv

## Nota metodológica

Los archivos trimestrales son cortes de seguimiento. Para reportar el estado actual se deben usar las medidas de último corte (`Hogares Ultimo Corte`, `Proyectos Ultimo Corte`) o filtrar explícitamente el periodo. Sumar todos los cortes trimestrales puede inflar proyectos, hogares y montos.
