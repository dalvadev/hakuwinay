# Trazabilidad analítica del modelo Power BI

Este documento describe las medidas DAX, transformaciones de Power Query, supuestos de análisis y criterios de interpretación usados en el proyecto `.pbip`.

## 1. Fuentes de datos

### Proyectos productivos FONCODES

Archivos CSV trimestrales ubicados en `dataset/`:

- `2024T1` a `2024T4`
- `2025T1` a `2025T4`
- `2026T1`

Campos principales utilizados:

- `EXPEDIENTE`
- `NOMBRE_PROY`
- `CONVENIO`
- `UBIGEO_TOTAL`
- `DEPARTAMENTO`
- `PROVINCIA`
- `DISTRITO`
- `CENTRO_POBLADO`
- `COD_UT`
- `UNIDAD_TERRITORIAL`
- `COD_SUB_TIPO_PROY`
- `SUB_TIPO_PROY`
- `RESUMEN_ETAPA`
- `FECHA_INICIO`
- `FECHA_TERMINO`
- `MONTO_APROB`
- `HOGARES`

### Dimensión ubigeo

Archivo: `dataset/ubigeo_distrito.csv`.

Uso:

- Normalización territorial por ubigeo distrital.
- Macrorregión y región natural.
- Coordenadas para análisis geográfico.
- Variables sociales: pobreza total, pobreza extrema, vulnerabilidad alimentaria e IDH.

## 2. Transformaciones de Power Query

Las transformaciones están documentadas en TMDL dentro de:

- `hakuwinay.SemanticModel/definition/tables/Fact_Proyectos.tmdl`
- `hakuwinay.SemanticModel/definition/tables/Dim_Ubigeo.tmdl`
- `hakuwinay.SemanticModel/definition/tables/Dim_Periodo.tmdl`
- `hakuwinay.SemanticModel/definition/tables/Dim_Proyecto.tmdl`
- `hakuwinay.SemanticModel/definition/tables/Dim_Etapa.tmdl`
- `hakuwinay.SemanticModel/definition/tables/Dim_UnidadTerritorial.tmdl`

### Fact_Proyectos

Transformaciones aplicadas:

1. Lectura de todos los CSV cuyo nombre inicia con `DS1-ProysProd`.
2. Detección de codificación por archivo:
   - UTF-8 con BOM cuando corresponde.
   - ISO-8859-1 para el archivo que no viene en UTF-8.
3. Promoción de encabezados.
4. Limpieza de nombres de columnas.
5. Extracción de `PeriodoCorte` desde el nombre del archivo.
6. Limpieza y estandarización de texto con `Text.Trim`, `Text.Clean` y `Text.Upper`.
7. Conversión de:
   - `MONTO_APROB` a número.
   - `HOGARES` a entero.
   - `FECHA_INICIO` y `FECHA_TERMINO` a fecha.
8. Creación de `UbigeoDistrito` con los seis primeros dígitos de `UBIGEO_TOTAL`.
9. Creación de:
   - `AnioCorte`
   - `TrimestreCorte`
   - `FechaCorte`
   - `EsUltimoCorte`
   - `NivelCobertura`
   - `ProyectoSnapshotKey`

### Dim_Ubigeo

Transformaciones aplicadas:

1. Lectura del CSV de ubigeos.
2. Selección de campos territoriales y sociales.
3. Renombrado de columnas a nombres analíticos.
4. Normalización de texto territorial en mayúsculas.
5. Conversión numérica de coordenadas e indicadores sociales.
6. Creación de `PrioridadSocial`:
   - `ALTA`: pobreza total >= 40% o pobreza extrema >= 15%.
   - `MEDIA`: pobreza total >= 25%.
   - `BAJA`: pobreza total < 25%.
   - `SIN DATO`: registros sin pobreza total.

### Dim_Periodo

Se construye desde `Fact_Proyectos` con periodos únicos:

- `FechaCorte`
- `Anio`
- `Trimestre`
- `PeriodoCorte`
- `OrdenPeriodo`

### Dim_Proyecto, Dim_Etapa y Dim_UnidadTerritorial

Se construyen como dimensiones derivadas desde la tabla de hechos para evitar duplicidad y facilitar filtros.

## 3. Modelo de datos

Modelo tipo estrella:

| Tabla | Tipo | Propósito |
|---|---|---|
| `Fact_Proyectos` | Hechos | Métricas de proyectos, hogares, monto y periodo |
| `Dim_Ubigeo` | Dimensión | Territorio, macrorregión e indicadores sociales |
| `Dim_Periodo` | Dimensión | Año, trimestre y corte |
| `Dim_Proyecto` | Dimensión | Información descriptiva del proyecto |
| `Dim_Etapa` | Dimensión | Estado o etapa resumida |
| `Dim_UnidadTerritorial` | Dimensión | Unidad territorial FONCODES |

Relaciones:

- `Fact_Proyectos[UbigeoDistrito]` -> `Dim_Ubigeo[Ubigeo]`
- `Fact_Proyectos[FechaCorte]` -> `Dim_Periodo[FechaCorte]`
- `Fact_Proyectos[CodigoProyecto]` -> `Dim_Proyecto[CodigoProyecto]`
- `Fact_Proyectos[ResumenEtapa]` -> `Dim_Etapa[ResumenEtapa]`
- `Fact_Proyectos[CodigoUT]` -> `Dim_UnidadTerritorial[CodigoUT]`

## 4. Medidas DAX documentadas

### Total Hogares Beneficiados

```DAX
Total Hogares Beneficiados =
SUM(Fact_Proyectos[Hogares])
```

Uso: mide hogares atendidos según el contexto de filtro aplicado.

### Total Proyectos

```DAX
Total Proyectos =
DISTINCTCOUNT(Fact_Proyectos[CodigoProyecto])
```

Uso: cuenta proyectos únicos por territorio, periodo o estado.

### Total Convenios

```DAX
Total Convenios =
DISTINCTCOUNT(Fact_Proyectos[Convenio])
```

Uso: estima cantidad de convenios distintos.

### Monto Aprobado

```DAX
Monto Aprobado =
SUM(Fact_Proyectos[MontoAprobado])
```

Uso: mide el monto financiero aprobado bajo el contexto de filtro.

### Distritos Intervenidos

```DAX
Distritos Intervenidos =
DISTINCTCOUNT(Fact_Proyectos[UbigeoDistrito])
```

Uso: calcula cobertura territorial efectiva a nivel distrital.

### Provincias Intervenidas

```DAX
Provincias Intervenidas =
DISTINCTCOUNT(Dim_Ubigeo[Provincia])
```

Uso: mide presencia provincial dentro del contexto territorial filtrado.

### Departamentos Intervenidos

```DAX
Departamentos Intervenidos =
DISTINCTCOUNT(Dim_Ubigeo[Departamento])
```

Uso: mide presencia departamental.

### Promedio Hogares por Proyecto

```DAX
Promedio Hogares por Proyecto =
DIVIDE([Total Hogares Beneficiados], [Total Proyectos])
```

Uso: indicador de escala promedio por proyecto.

### Inversión Promedio por Hogar

```DAX
Inversion Promedio por Hogar =
DIVIDE([Monto Aprobado], [Total Hogares Beneficiados])
```

Uso: indicador referencial de esfuerzo financiero por hogar.

### Hogares Último Corte

```DAX
Hogares Ultimo Corte =
CALCULATE(
    [Total Hogares Beneficiados],
    Fact_Proyectos[EsUltimoCorte] = TRUE()
)
```

Uso: indicador recomendado para reportar estado actual.

### Proyectos Último Corte

```DAX
Proyectos Ultimo Corte =
CALCULATE(
    [Total Proyectos],
    Fact_Proyectos[EsUltimoCorte] = TRUE()
)
```

Uso: proyectos activos o reportados en el último corte disponible.

### Hogares Huánuco

```DAX
Hogares Huanuco =
CALCULATE(
    [Total Hogares Beneficiados],
    Dim_Ubigeo[Departamento] = "HUANUCO"
)
```

Uso: métrica de seguimiento regional/local.

### Participación Hogares %

```DAX
Participacion Hogares % =
DIVIDE(
    [Total Hogares Beneficiados],
    CALCULATE(
        [Total Hogares Beneficiados],
        ALL(Dim_Ubigeo[Departamento])
    )
)
```

Uso: mide peso relativo de un territorio sobre el total.

### Cobertura Distrital %

```DAX
Cobertura Distrital % =
DIVIDE(
    [Distritos Intervenidos],
    DISTINCTCOUNT(Dim_Ubigeo[Ubigeo])
)
```

Uso: aproxima cobertura distrital sobre el universo de distritos presentes en la dimensión territorial.

### Pobreza Promedio Distritos Intervenidos

```DAX
Pobreza Promedio Distritos Intervenidos =
AVERAGE(Dim_Ubigeo[PobrezaTotal])
```

Uso: contextualiza la necesidad social de territorios intervenidos.

### Vulnerabilidad Alimentaria Promedio

```DAX
Vulnerabilidad Alimentaria Promedio =
AVERAGE(Dim_Ubigeo[IndiceVulnerabilidadAlimentaria])
```

Uso: complementa la lectura de priorización.

## 5. Supuestos de análisis

1. Los CSV trimestrales son cortes o snapshots. No deben sumarse como si fueran beneficiarios históricos únicos.
2. `HOGARES` se interpreta como hogares atendidos/aprobados por proyecto según el dataset fuente.
3. `MONTO_APROB` se interpreta como monto aprobado y no necesariamente como ejecución financiera devengada.
4. `UBIGEO_TOTAL` contiene más granularidad que distrito; para relación territorial se usan los seis primeros dígitos.
5. La dimensión ubigeo complementaria aporta variables sociales referenciales para priorización.
6. El WMS de GEO PERÚ se revisó como referencia geográfica, pero no se usa como tabla principal porque el WFS está deshabilitado.
7. Las métricas de pobreza/vulnerabilidad deben interpretarse como criterios de priorización, no como evaluación causal del programa.
8. El enfoque Huánuco es una vista regional del modelo nacional, no un dataset separado.

## 6. Reglas de interpretación

- Para estado actual usar `Hogares Ultimo Corte` y `Proyectos Ultimo Corte`.
- Para evolución usar `Dim_Periodo[PeriodoCorte]`.
- Para ranking territorial usar filtros explícitos de periodo.
- Para comparar eficiencia financiera usar `Inversion Promedio por Hogar`, segmentada por territorio y subtipo.
- Para priorización cruzar hogares, cobertura distrital, pobreza y vulnerabilidad.

## 7. Validación inicial del modelo

Validación realizada sobre los datos cargados:

- Filas de snapshot: 25,114.
- Proyectos distintos: 2,878.
- Periodos: 2024T1 a 2026T1.
- Último corte: 2026T1.
- Hogares último corte: 490,745.
- Monto aprobado último corte: S/ 2,580.3 millones.
- Departamentos intervenidos: 23.
- Distritos intervenidos: 811.
- Ubigeos sin relación contra `Dim_Ubigeo`: 0.
- Huánuco: 29,857 hogares, 180 proyectos y 47 distritos.

## 8. Decisiones basadas en datos

| Decisión | Evidencia | Acción recomendada |
|---|---|---|
| Priorizar territorios con alta pobreza y menor cobertura relativa | 522 distritos intervenidos se clasifican como prioridad alta | Cruzar ranking distrital con pobreza, pobreza extrema y hogares atendidos |
| Monitorear concentración territorial | Top 5 departamentos concentran 42.1% de hogares | Evaluar si la concentración responde a brechas o restricciones operativas |
| Gestionar eficiencia referencial | Promedio nacional aproximado: S/ 5,258 por hogar | Comparar por territorio, subtipo y geografía |
| Fortalecer seguimiento en Huánuco | 29,857 hogares, 180 proyectos y 47 distritos | Priorizar análisis provincial y distrital |
| Evitar doble conteo | Los archivos son snapshots trimestrales | Usar último corte para estado actual y serie temporal para evolución |
