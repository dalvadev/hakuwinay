# Modelo analitico Haku Winay / Noa Jayatai

> Documento complementario: ver `docs/trazabilidad-analitica.md` para medidas DAX, transformaciones de Power Query, supuestos de análisis y reglas de interpretación.

## Decision de modelado

La fuente trimestral disponible en `dataset/` corresponde a proyectos productivos y hogares beneficiados por proyecto. Por eso el modelo usa una tabla de hechos de snapshots trimestrales (`Fact_Proyectos`) y trata `Hogares` como indicador principal de cobertura. No se asume que cada fila sea un beneficiario individual.

Los archivos trimestrales son cortes acumulados/snapshot. Para evitar lecturas duplicadas, los indicadores del estado actual deben usar las medidas de ultimo corte (`Hogares Ultimo Corte`, `Proyectos Ultimo Corte`) o filtrar `Dim_Periodo`. Las medidas sin filtro temporal sirven para analizar evolucion y acumulacion de snapshots, no para afirmar beneficiarios unicos historicos.

## Tablas

- `Fact_Proyectos`: proyectos por periodo de corte, con monto aprobado, hogares, estado, unidad territorial y ubigeo de distrito.
- `Dim_Ubigeo`: ubigeo distrital descargable, con departamento, provincia, distrito, macrorregion, coordenadas e indicadores de pobreza/vulnerabilidad.
- `Dim_Periodo`: periodos trimestrales detectados desde los nombres de archivo.
- `Dim_Proyecto`: catalogo de proyectos.
- `Dim_Etapa`: etapa resumida del proyecto.
- `Dim_UnidadTerritorial`: unidades territoriales de FONCODES.

## Medidas principales

- `Total Hogares Beneficiados`
- `Total Proyectos`
- `Monto Aprobado`
- `Distritos Intervenidos`
- `Cobertura Distrital %`
- `Hogares Ultimo Corte`
- `Proyectos Ultimo Corte`
- `Hogares Huanuco`
- `Pobreza Promedio Distritos Intervenidos`
- `Vulnerabilidad Alimentaria Promedio`

## Nota sobre beneficiarios georreferenciados

El WMS de GEO PERU `fondoces_haku_flag` responde como mapa, pero el servicio WFS devuelve `Service WFS is disabled`. Por ese motivo no se usa como tabla principal del modelo. Puede emplearse como capa geoespacial de referencia si Power BI o un visual externo permite consumir WMS, pero no como fuente tabular directa para relaciones y medidas.

## Validacion inicial

- Filas de snapshot cargables desde los 9 CSV: 25,114.
- Proyectos distintos: 2,878.
- Periodos detectados: 2024T1 a 2026T1.
- Departamentos con intervencion: 23.
- Distritos intervenidos: 811.
- Ubigeos de proyectos sin match en `Dim_Ubigeo`: 0.
- Ultimo corte 2026T1: 2,878 proyectos, 490,745 hogares y monto aprobado 2,580,299,748.
- Huanuco en 2026T1: 29,857 hogares.

## Paginas sugeridas

El reporte queda con paginas base:

- Inicio
- Resumen ejecutivo
- Analisis territorial
- Analisis temporal
- Priorizacion territorial
- Enfoque Huanuco
- Hallazgos y recomendaciones
