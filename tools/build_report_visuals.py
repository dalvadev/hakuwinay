import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "hakuwinay.Report"
PAGES_DIR = REPORT_DIR / "definition" / "pages"
THEME_PATH = REPORT_DIR / "StaticResources" / "SharedResources" / "BaseThemes" / "CY26SU05.json"
REPORT_PATH = REPORT_DIR / "definition" / "report.json"
REGISTERED_DIR = REPORT_DIR / "StaticResources" / "RegisteredResources"
ASSET_DIR = ROOT / "assets" / "images"

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.7.0/schema.json"
ASSETS = {
    "background-dashboard.png": ASSET_DIR / "background-dashboard.png",
    "foncodes-logo.png": ASSET_DIR / "foncodes-logo.png",
    "midis-logo.png": ASSET_DIR / "midis-logo.png",
    "unheval.png": ASSET_DIR / "unheval.png",
    "icon-projects.png": ASSET_DIR / "icon-projects.png",
    "icon-households.png": ASSET_DIR / "icon-households.png",
    "icon-money.png": ASSET_DIR / "icon-money.png",
    "icon-districts.png": ASSET_DIR / "icon-districts.png",
    "icon-priority.png": ASSET_DIR / "icon-priority.png",
    "icon-coverage.png": ASSET_DIR / "icon-coverage.png",
}

PALETTE = {
    "blue": "#002D64",
    "gold": "#DA971D",
    "teal": "#007577",
    "soft_teal": "#58A4A5",
    "gray": "#B3B4B5",
}


def measure(entity, prop):
    return {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }


def column(entity, prop, active=False):
    data = {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if active:
        data["active"] = True
    return data


def visual(name, visual_type, x, y, w, h, z, tab, query_state=None, sort=None, objects=None):
    data = {
        "$schema": SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": tab},
        "visual": {"visualType": visual_type, "drillFilterOtherVisuals": True},
    }
    if query_state:
        data["visual"]["query"] = {"queryState": query_state}
        if sort:
            data["visual"]["query"]["sortDefinition"] = {"sort": sort}
    if objects:
        data["visual"]["objects"] = objects
    return data


def text_style(size, color, weight="400", family="Segoe UI"):
    return {"fontFamily": family, "fontSize": f"{size}pt", "fontWeight": weight, "color": color}


def textbox(name, x, y, w, h, z, tab, text, style=None):
    paragraphs = []
    for line in text.split("\n"):
        run = {"value": line}
        if style:
            run["textStyle"] = style
        paragraphs.append({"textRuns": [run]})
    return visual(
        name,
        "textbox",
        x,
        y,
        w,
        h,
        z,
        tab,
        objects={"general": [{"properties": {"paragraphs": paragraphs}}]},
    )


def image_visual(name, item_name, x, y, w, h, z, tab):
    return visual(
        name,
        "image",
        x,
        y,
        w,
        h,
        z,
        tab,
        objects={
            "general": [
                {
                    "properties": {
                        "imageUrl": {
                            "expr": {
                                "ResourcePackageItem": {
                                    "PackageName": "RegisteredResources",
                                    "PackageType": 1,
                                    "ItemName": item_name,
                                }
                            }
                        }
                    }
                }
            ]
        },
    )


def nav_visual():
    data = visual("nav_lateral", "pageNavigator", 30, 132, 145, 330, 120, 5)
    data["visual"]["visualContainerObjects"] = {}
    data["howCreated"] = "InsertVisualButton"
    return data


def slicer(name, x, y, w, h, tab, entity, prop):
    return visual(
        name,
        "slicer",
        x,
        y,
        w,
        h,
        30,
        tab,
        query_state={"Values": {"projections": [column(entity, prop, True)]}},
        objects={
            "data": [
                {
                    "properties": {
                        "mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}},
                    }
                }
            ],
            "selection": [
                {
                    "properties": {
                        "singleSelect": {"expr": {"Literal": {"Value": "false"}}},
                    }
                }
            ],
        },
    )


def card(name, x, y, w, h, z, tab, measure_name, icon="icon-projects.png"):
    data = visual(
        name,
        "card",
        x,
        y,
        w,
        h,
        z,
        tab,
        query_state={"Values": {"projections": [measure("Fact_Proyectos", measure_name)]}},
        sort=[{"field": measure("Fact_Proyectos", measure_name)["field"], "direction": "Descending"}],
        objects={
            "labels": [
                {
                    "properties": {
                        "color": {"solid": {"color": PALETTE["blue"]}},
                        "labelDisplayUnits": 0,
                    }
                }
            ],
            "categoryLabels": [
                {
                    "properties": {
                        "show": True,
                        "color": {"solid": {"color": PALETTE["blue"]}},
                    }
                }
            ],
        },
    )
    data["_kpiIcon"] = icon
    return data


def bar(name, x, y, w, h, z, tab, entity, prop, measure_name):
    return visual(
        name,
        "barChart",
        x,
        y,
        w,
        h,
        z,
        tab,
        query_state={
            "Category": {"projections": [column(entity, prop, True)]},
            "Y": {"projections": [measure("Fact_Proyectos", measure_name)]},
        },
        sort=[{"field": measure("Fact_Proyectos", measure_name)["field"], "direction": "Descending"}],
    )


def column_chart(name, x, y, w, h, z, tab, entity, prop, measure_name):
    return visual(
        name,
        "columnChart",
        x,
        y,
        w,
        h,
        z,
        tab,
        query_state={
            "Category": {"projections": [column(entity, prop, True)]},
            "Y": {"projections": [measure("Fact_Proyectos", measure_name)]},
        },
        sort=[{"field": column(entity, prop)["field"], "direction": "Ascending"}],
    )


def line(name, x, y, w, h, z, tab, measure_name):
    return visual(
        name,
        "lineChart",
        x,
        y,
        w,
        h,
        z,
        tab,
        query_state={
            "Category": {"projections": [column("Dim_Periodo", "PeriodoCorte", True)]},
            "Y": {"projections": [measure("Fact_Proyectos", measure_name)]},
        },
        sort=[{"field": column("Dim_Periodo", "OrdenPeriodo")["field"], "direction": "Ascending"}],
    )


def donut(name, x, y, w, h, z, tab, entity, prop, measure_name):
    return visual(
        name,
        "donutChart",
        x,
        y,
        w,
        h,
        z,
        tab,
        query_state={
            "Category": {"projections": [column(entity, prop, True)]},
            "Y": {"projections": [measure("Fact_Proyectos", measure_name)]},
        },
    )


def table(name, x, y, w, h, z, tab, projections):
    return visual(name, "tableEx", x, y, w, h, z, tab, query_state={"Values": {"projections": projections}})


def filter_panel():
    return [
        textbox("filter_title", 1090, 132, 130, 32, 60, 60, "Filtros", text_style(13, PALETTE["blue"], "700", "Segoe UI Semibold")),
        slicer("slicer_anio", 1086, 176, 150, 58, 61, "Dim_Periodo", "Anio"),
        slicer("slicer_depto", 1086, 250, 150, 58, 62, "Dim_Ubigeo", "Departamento"),
        slicer("slicer_prov", 1086, 324, 150, 58, 63, "Dim_Ubigeo", "Provincia"),
        slicer("slicer_etapa", 1086, 398, 150, 58, 64, "Dim_Etapa", "ResumenEtapa"),
        slicer("slicer_tipo", 1086, 472, 150, 58, 65, "Dim_Proyecto", "SubTipoProyecto"),
    ]


def chrome(page_title, subtitle):
    return [
        image_visual("bg_dashboard", "background-dashboard.png", 0, 0, 1280, 720, 0, 0),
        textbox("title", 205, 34, 660, 40, 100, 1, page_title, text_style(22, PALETTE["blue"], "800", "Segoe UI Semibold")),
        textbox("subtitle", 206, 78, 470, 24, 100, 2, subtitle, text_style(9.5, PALETTE["blue"], "500")),
        image_visual("logo_foncodes", "foncodes-logo.png", 890, 36, 170, 42, 110, 3),
        image_visual("logo_midis", "midis-logo.png", 1072, 34, 118, 36, 110, 4),
        image_visual("logo_unheval", "unheval.png", 1198, 36, 54, 18, 110, 5),
        nav_visual(),
    ]


def write_page(page, visuals):
    visuals_dir = PAGES_DIR / page / "visuals"
    if visuals_dir.exists():
        shutil.rmtree(visuals_dir)
    visuals_dir.mkdir(parents=True, exist_ok=True)
    expanded = []
    for item in visuals:
        icon = item.pop("_kpiIcon", None)
        expanded.append(item)
        if icon:
            pos = item["position"]
            expanded.append(
                image_visual(
                    f"{item['name']}_icon",
                    icon,
                    pos["x"] + 12,
                    pos["y"] + 18,
                    48,
                    48,
                    pos["z"] + 2,
                    pos["tabOrder"] + 100,
                )
            )

    for index, item in enumerate(expanded, start=1):
        folder = visuals_dir / f"{index:02d}_{item['name']}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "visual.json").write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def register_assets():
    REGISTERED_DIR.mkdir(parents=True, exist_ok=True)
    create_icon_assets()
    for name, src in ASSETS.items():
        if not src.exists():
            raise FileNotFoundError(src)
        shutil.copy2(src, REGISTERED_DIR / name)

    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    packages = report.setdefault("resourcePackages", [])
    reg = next((pkg for pkg in packages if pkg.get("name") == "RegisteredResources"), None)
    if reg is None:
        reg = {"name": "RegisteredResources", "type": "RegisteredResources", "items": []}
        packages.append(reg)
    items = reg.setdefault("items", [])
    existing = {item.get("name") for item in items}
    for name in ASSETS:
        if name not in existing:
            items.append({"name": name, "path": name, "type": "Image"})
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def create_icon_assets():
    from PIL import Image, ImageDraw

    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    specs = {
        "icon-projects.png": (PALETTE["blue"], "clipboard"),
        "icon-households.png": (PALETTE["gold"], "people"),
        "icon-money.png": (PALETTE["teal"], "coins"),
        "icon-districts.png": (PALETTE["blue"], "building"),
        "icon-priority.png": (PALETTE["gold"], "target"),
        "icon-coverage.png": (PALETTE["soft_teal"], "map"),
    }
    for filename, (color, glyph) in specs.items():
        img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.ellipse((4, 4, 124, 124), fill=color)
        white = (255, 255, 255, 255)
        if glyph == "clipboard":
            draw.rounded_rectangle((42, 26, 88, 100), radius=7, outline=white, width=7)
            draw.rounded_rectangle((52, 18, 78, 34), radius=5, outline=white, width=6)
            for y in (48, 64, 80):
                draw.line((52, y, 78, y), fill=white, width=5)
        elif glyph == "people":
            draw.ellipse((54, 26, 74, 46), outline=white, width=6)
            draw.ellipse((30, 42, 48, 60), outline=white, width=6)
            draw.ellipse((80, 42, 98, 60), outline=white, width=6)
            draw.rounded_rectangle((42, 58, 86, 98), radius=12, outline=white, width=7)
            draw.arc((20, 62, 58, 104), 190, 350, fill=white, width=6)
            draw.arc((70, 62, 108, 104), 190, 350, fill=white, width=6)
        elif glyph == "coins":
            for y in (34, 52, 70):
                draw.ellipse((32, y, 78, y + 18), outline=white, width=5)
                draw.line((32, y + 9, 32, y + 27), fill=white, width=5)
                draw.line((78, y + 9, 78, y + 27), fill=white, width=5)
            draw.ellipse((76, 72, 106, 102), outline=white, width=5)
            draw.text((84, 78), "S/", fill=white)
        elif glyph == "building":
            draw.polygon([(34, 102), (34, 50), (64, 28), (94, 50), (94, 102)], outline=white)
            draw.line((34, 102, 94, 102), fill=white, width=7)
            draw.rectangle((56, 72, 72, 102), outline=white, width=5)
            for x in (44, 78):
                draw.rectangle((x, 56, x + 10, 68), outline=white, width=4)
        elif glyph == "target":
            draw.ellipse((28, 28, 100, 100), outline=white, width=7)
            draw.ellipse((44, 44, 84, 84), outline=white, width=6)
            draw.ellipse((58, 58, 70, 70), fill=white)
            draw.line((70, 58, 100, 28), fill=white, width=6)
        elif glyph == "map":
            draw.line((30, 36, 30, 96, 54, 84, 78, 96, 98, 82), fill=white, width=6)
            draw.line((54, 28, 54, 84), fill=white, width=5)
            draw.line((78, 40, 78, 96), fill=white, width=5)
            draw.ellipse((82, 30, 100, 48), outline=white, width=5)
            draw.line((91, 48, 91, 64), fill=white, width=5)
        img.save(ASSET_DIR / filename)


def build_theme():
    theme = {
        "name": "Haku Winay Ejecutivo",
        "dataColors": [PALETTE["blue"], PALETTE["gold"], PALETTE["teal"], PALETTE["soft_teal"], PALETTE["gray"]],
        "foreground": PALETTE["blue"],
        "foregroundNeutralSecondary": "#4B5D73",
        "foregroundNeutralTertiary": PALETTE["gray"],
        "background": "#FFFFFF",
        "backgroundLight": "#F8FBFF",
        "backgroundNeutral": "#D7E4F2",
        "tableAccent": PALETTE["blue"],
        "good": PALETTE["teal"],
        "neutral": PALETTE["gold"],
        "bad": "#D44D3A",
        "textClasses": {
            "callout": {"fontSize": 28, "fontFace": "DIN", "color": PALETTE["blue"]},
            "title": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": PALETTE["blue"]},
            "header": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": PALETTE["blue"]},
            "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": "#334E68"},
        },
        "visualStyles": {
            "*": {
                "*": {
                    "background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 3}],
                    "border": [{"show": True, "color": {"solid": {"color": "#D4E2F2"}}, "width": 1, "radius": 10}],
                    "title": [{"show": True, "fontColor": {"solid": {"color": PALETTE["blue"]}}, "textSize": 11}],
                    "visualHeader": [{"show": False}],
                    "categoryAxis": [{"gridlineStyle": "dotted", "concatenateLabels": False}],
                    "valueAxis": [{"gridlineStyle": "dotted"}],
                }
            },
            "image": {"*": {"background": [{"show": False, "transparency": 100}], "border": [{"show": False}], "visualHeader": [{"show": False}]}},
            "textbox": {"*": {"background": [{"show": False, "transparency": 100}], "border": [{"show": False}], "visualHeader": [{"show": False}]}},
            "card": {
                "*": {
                    "background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                    "border": [{"show": True, "color": {"solid": {"color": "#D7E4F2"}}, "width": 1, "radius": 12}],
                    "labels": [{"color": {"solid": {"color": PALETTE["blue"]}}, "labelDisplayUnits": 0}],
                    "categoryLabels": [{"show": True, "color": {"solid": {"color": PALETTE["blue"]}}}],
                }
            },
            "slicer": {
                "*": {
                    "background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                    "border": [{"show": True, "color": {"solid": {"color": "#D7E4F2"}}, "width": 1, "radius": 10}],
                    "items": [{"fontColor": {"solid": {"color": PALETTE["blue"]}}, "padding": 4}],
                    "title": [{"show": True, "fontColor": {"solid": {"color": PALETTE["blue"]}}, "textSize": 10}],
                    "data": [{"mode": "Dropdown"}],
                }
            },
            "tableEx": {
                "*": {
                    "grid": [{"gridVertical": True, "gridVerticalColor": {"solid": {"color": "#E1E8F0"}}, "gridHorizontal": True, "gridHorizontalColor": {"solid": {"color": "#E1E8F0"}}}],
                    "columnHeaders": [{"fontColor": {"solid": {"color": "#FFFFFF"}}, "backColor": {"solid": {"color": PALETTE["blue"]}}, "fontFamily": "Segoe UI Semibold"}],
                    "values": [{"fontColor": {"solid": {"color": PALETTE["blue"]}}, "backColor": {"solid": {"color": "#FFFFFF"}}, "fontFamily": "Segoe UI"}],
                    "total": [{"fontColor": {"solid": {"color": PALETTE["blue"]}}, "backColor": {"solid": {"color": "#F6F8FB"}}}],
                }
            },
            "pageNavigator": {
                "*": {
                    "background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                    "border": [{"show": True, "color": {"solid": {"color": PALETTE["blue"]}}, "width": 1, "radius": 10}],
                    "visualHeader": [{"show": False}],
                }
            },
            "page": {"*": {"outspace": [{"color": {"solid": {"color": "#FFFFFF"}}}], "background": [{"transparency": 100}]}},
        },
    }
    THEME_PATH.write_text(json.dumps(theme, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build():
    register_assets()
    build_theme()

    write_page(
        "inicio",
        chrome("Análisis de Proyectos Productivos Haku Wiñay / Noa Jayatai", "FONCODES / MIDIS   |   Perú")
        + [
            textbox("intro", 205, 138, 500, 165, 30, 10, "Dashboard de cobertura territorial\nSeguimiento de proyectos productivos, hogares atendidos, inversión y priorización social para mejorar la focalización de intervenciones públicas rurales.", text_style(13, "#002B5C", "600")),
            card("kpi_proyectos", 720, 128, 160, 90, 30, 11, "Proyectos Ultimo Corte", "icon-projects.png"),
            card("kpi_hogares", 898, 128, 160, 90, 30, 12, "Hogares Ultimo Corte", "icon-households.png"),
            card("kpi_monto", 720, 235, 160, 90, 30, 13, "Monto Aprobado", "icon-money.png"),
            card("kpi_distritos", 898, 235, 160, 90, 30, 14, "Distritos Intervenidos", "icon-districts.png"),
            line("line_inicio", 205, 340, 420, 210, 30, 15, "Total Hogares Beneficiados"),
            bar("bar_inicio", 650, 340, 408, 210, 30, 16, "Dim_Ubigeo", "Departamento", "Total Hogares Beneficiados"),
        ],
    )

    write_page(
        "resumen",
        chrome("Resumen Ejecutivo", "Cobertura, inversión y alcance territorial")
        + [
            card("kpi_hogares", 205, 128, 170, 90, 30, 10, "Hogares Ultimo Corte", "icon-households.png"),
            card("kpi_proyectos", 392, 128, 170, 90, 30, 11, "Proyectos Ultimo Corte", "icon-projects.png"),
            card("kpi_inversion", 579, 128, 170, 90, 30, 12, "Monto Aprobado", "icon-money.png"),
            card("kpi_distritos", 766, 128, 170, 90, 30, 13, "Distritos Intervenidos", "icon-districts.png"),
            bar("bar_deptos", 205, 245, 350, 250, 30, 14, "Dim_Ubigeo", "Departamento", "Total Hogares Beneficiados"),
            line("line_resumen", 575, 245, 335, 250, 30, 15, "Total Hogares Beneficiados"),
            donut("donut_macro", 930, 245, 130, 250, 30, 16, "Dim_Ubigeo", "MacrorregionINEI", "Total Hogares Beneficiados"),
            table("tabla_resumen", 205, 520, 855, 145, 30, 17, [column("Dim_Ubigeo", "Departamento"), measure("Fact_Proyectos", "Total Hogares Beneficiados"), measure("Fact_Proyectos", "Total Proyectos")]),
        ]
        + filter_panel(),
    )

    write_page(
        "territorial",
        chrome("Análisis Territorial", "Concentración por departamento, provincia y distrito")
        + [
            bar("bar_prov", 205, 138, 395, 260, 30, 10, "Dim_Ubigeo", "Provincia", "Total Hogares Beneficiados"),
            bar("bar_dist", 625, 138, 435, 260, 30, 11, "Dim_Ubigeo", "Distrito", "Total Hogares Beneficiados"),
            donut("donut_region", 205, 425, 260, 230, 30, 12, "Dim_Ubigeo", "MacrorregionINEI", "Total Hogares Beneficiados"),
            table("matriz_territorial", 490, 425, 570, 230, 30, 13, [column("Dim_Ubigeo", "Departamento"), column("Dim_Ubigeo", "Provincia"), column("Dim_Ubigeo", "Distrito"), measure("Fact_Proyectos", "Total Hogares Beneficiados")]),
        ]
        + filter_panel(),
    )

    write_page(
        "temporal",
        chrome("Análisis Temporal", "Evolución trimestral de proyectos, hogares e inversión")
        + [
            line("line_hogares", 205, 138, 420, 255, 30, 10, "Total Hogares Beneficiados"),
            column_chart("col_proyectos", 650, 138, 410, 255, 30, 11, "Dim_Periodo", "PeriodoCorte", "Total Proyectos"),
            line("line_monto", 205, 420, 420, 225, 30, 12, "Monto Aprobado"),
            table("tabla_periodo", 650, 420, 410, 225, 30, 13, [column("Dim_Periodo", "PeriodoCorte"), measure("Fact_Proyectos", "Total Hogares Beneficiados"), measure("Fact_Proyectos", "Total Proyectos"), measure("Fact_Proyectos", "Monto Aprobado")]),
        ]
        + filter_panel(),
    )

    write_page(
        "priorizacion",
        chrome("Priorización", "Cobertura frente a pobreza y vulnerabilidad territorial")
        + [
            card("kpi_pobreza", 205, 128, 190, 90, 30, 10, "Pobreza Promedio Distritos Intervenidos", "icon-priority.png"),
            card("kpi_vuln", 415, 128, 190, 90, 30, 11, "Vulnerabilidad Alimentaria Promedio", "icon-priority.png"),
            card("kpi_cobertura", 625, 128, 190, 90, 30, 12, "Cobertura Distrital %", "icon-coverage.png"),
            donut("donut_prioridad", 835, 128, 225, 190, 30, 13, "Dim_Ubigeo", "PrioridadSocial", "Total Hogares Beneficiados"),
            bar("bar_prioridad", 205, 345, 390, 300, 30, 14, "Dim_Ubigeo", "PrioridadSocial", "Total Hogares Beneficiados"),
            table("tabla_prioridad", 620, 345, 440, 300, 30, 15, [column("Dim_Ubigeo", "Departamento"), column("Dim_Ubigeo", "Distrito"), column("Dim_Ubigeo", "PrioridadSocial"), column("Dim_Ubigeo", "PobrezaTotal"), measure("Fact_Proyectos", "Total Hogares Beneficiados")]),
        ]
        + filter_panel(),
    )

    write_page(
        "huanuco",
        chrome("Huánuco", "Enfoque territorial local y comparación de cobertura")
        + [
            card("kpi_hco", 205, 128, 190, 90, 30, 10, "Hogares Huanuco", "icon-households.png"),
            card("kpi_prom", 415, 128, 190, 90, 30, 11, "Promedio Hogares por Proyecto", "icon-projects.png"),
            card("kpi_inv", 625, 128, 190, 90, 30, 12, "Inversion Promedio por Hogar", "icon-money.png"),
            bar("bar_hco_dist", 205, 255, 420, 355, 30, 13, "Dim_Ubigeo", "Distrito", "Total Hogares Beneficiados"),
            table("tabla_hco", 650, 255, 410, 355, 30, 14, [column("Dim_Ubigeo", "Provincia"), column("Dim_Ubigeo", "Distrito"), column("Dim_Ubigeo", "PrioridadSocial"), column("Dim_Ubigeo", "PobrezaTotal"), measure("Fact_Proyectos", "Total Hogares Beneficiados"), measure("Fact_Proyectos", "Total Proyectos")]),
        ]
        + filter_panel(),
    )

    write_page(
        "recomendaciones",
        chrome("Conclusiones", "Hallazgos y recomendaciones para la gestión pública")
        + [
            textbox("hallazgos", 205, 145, 400, 360, 30, 10, "Hallazgos principales\n1. La cobertura se concentra en territorios rurales con presencia sostenida.\n2. El último corte 2026T1 debe usarse como estado actual.\n3. Los snapshots sirven para evolución, no para beneficiarios únicos acumulados.\n4. La dimensión ubigeo permite cruzar cobertura con pobreza y vulnerabilidad.\n5. Huánuco cuenta con lectura local para seguimiento.", text_style(11, "#002B5C", "500")),
            textbox("recomendaciones", 635, 145, 425, 360, 30, 11, "Recomendaciones\n1. Priorizar distritos con alta pobreza y menor cobertura relativa.\n2. Monitorear cambios por trimestre.\n3. Usar rankings territoriales para focalización provincial y distrital.\n4. Complementar con beneficiarios georreferenciados si GEO PERÚ habilita WFS.\n5. Mantener filtros por periodo para evitar doble conteo.", text_style(11, "#002B5C", "500")),
            card("kpi_rec_hogares", 205, 535, 190, 90, 30, 12, "Hogares Ultimo Corte", "icon-households.png"),
            card("kpi_rec_dist", 415, 535, 190, 90, 30, 13, "Distritos Intervenidos", "icon-districts.png"),
            card("kpi_rec_cob", 625, 535, 190, 90, 30, 14, "Cobertura Distrital %", "icon-coverage.png"),
            card("kpi_rec_hco", 835, 535, 225, 90, 30, 15, "Hogares Huanuco", "icon-households.png"),
        ]
        + filter_panel(),
    )


if __name__ == "__main__":
    build()
