import csv
import html
import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SITE = "https://verdadmilanesa.uy"
STATIC_PAGES = ("solaria.html", "hif.html", "basura.html", "bps.html", "ose.html", "casupa.html", "mercosur.html", "cerrolargo.html", "salto.html", "sanjose.html", "ia.html", "seguridadvial.html", "bolsillo.html", "correo.html", "ciberseguridad.html", "playas.html", "hamburguesa.html", "asse.html")
COPY_FILES = ("404.html", "favicon.svg")


def sin_html(url):
    """Enlace interno a una página del sitio sin .html (Cloudflare Pages redirige /pagina.html a /pagina)."""
    return re.sub(r"^(?:\./)?([a-z_]+)\.html(?=$|[#?])", r"/\1", url)
CORRECTION_STATES = {"recibida", "en_revision", "aceptada", "rechazada"}
FIELDS = (
    "id",
    "name",
    "grupo",
    "credito_miles_uyu",
    "ejecutado_miles_uyu",
    "remuneraciones_miles_uyu",
)
TOTALS = {
    "credito_miles_uyu": 1_028_742_295,
    "ejecutado_miles_uyu": 997_951_745,
    "remuneraciones_miles_uyu": 288_451_278,
}


def load_data(name):
    return json.loads((ROOT / "datos" / name).read_text(encoding="utf-8"))


def write_csv(public, name, rows):
    with (public / name).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=tuple(rows[0]), delimiter=";", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_employment(data, spending):
    employment = load_data("empleo_2025.json")
    figures_by_id = {row["id"]: row for row in data["incisos"]}
    payroll = spending["desglose_remuneraciones_por_inciso"]
    if len(employment["organismos"]) != 84 or len(employment["unidades"]) != 270:
        raise ValueError("La cobertura por organismo o unidad no coincide con los cuadros oficiales.")
    for field, total in {"fp": 305097, "nfp": 13172, "vinculos": 318269,
                         "politico_p": 1174, "confianza_q": 893, "administrativo_c": 33063}.items():
        if sum(row[field] for row in employment["organismos"]) != total:
            raise ValueError(f"El total de {field} no concilia con ONSC.")
    for row in employment["organismos"]:
        figure = figures_by_id.get(row["id"], {})
        row.update({key: figure.get(key) for key in FIELDS[3:]})
        row.update({key: payroll.get(row["id"], {}).get(key) for key in next(iter(payroll.values()))})
    return employment


def build_optimization(data):
    options = load_data("optimizacion_2025.json")
    for row in options["rubros"]:
        row["ahorro_bruto_uyu"] = [
            round(row["base_uyu"] * row["cobertura_pct"] * rate / 10000)
            for rate in row["reducciones_pct"]
        ]
    options["ahorro_bruto_uyu"] = [
        sum(row["ahorro_bruto_uyu"][index] for row in options["rubros"])
        for index in range(len(options["escenarios"]))
    ]
    options["base_rubros_uyu"] = sum(row["base_uyu"] for row in options["rubros"])
    options["gasto_modelado_rubros_uyu"] = [
        options["base_rubros_uyu"] - savings for savings in options["ahorro_bruto_uyu"]
    ]
    pilot = data["observacion"].copy()
    pilot["monto_involucrado_uyu"] = pilot.pop("monto_observado_uyu")
    pilot["base_monto"] = "Factura observada, importe nominal."
    pilot["url"] = data["fuentes"]["tcr"]["url"]
    options["observaciones"].append(pilot)
    options["observaciones"].sort(key=lambda row: row["fecha"])
    bps = options["caso_bps"]
    bps["tramites"] = bps["reconocimientos"] + bps["jubilaciones"]
    difference = bps["tramites"] * (bps["minutos_antes"] - bps["minutos_despues"])
    bps["horas_estimadas"], bps["minutos_estimados_restantes"] = divmod(difference, 60)
    return options


def build_income_and_territory(data):
    review = load_data("ingresos_y_territorio_2025.json")
    amounts = {row["id"]: row["monto_miles_uyu"] for row in review["ingresos"]}
    components = [row["monto_miles_uyu"] for row in review["ingresos"] if row["nivel"] == "componente"]
    if (sum(components) != amounts["total"] or amounts["directos"] + amounts["indirectos"] != amounts["impuestos"]
            or amounts["impuestos"] + amounts["tasas"] != amounts["tributarios"]):
        raise ValueError("Las cifras de recursos no concilian con los cuadros 24 y 25.")
    review["impuestos_miles_uyu"] = amounts["impuestos"]
    review["recursos_miles_uyu"] = amounts["total"]
    for row in review["ingresos"]:
        row["porcentaje_recursos"] = round(100 * row["monto_miles_uyu"] / amounts["total"], 2)
        page = {24: 56, 25: 57}[row["cuadro"]]
        row["fuente"] = f"{data['fuentes']['rendicion']['url']}#page={page}"

    employment = data["empleo"]
    locations = {row["territorio"]: row for row in employment["territorios"]}
    departments = review["departamentos"]
    if len(departments) != 19 or len({row["departamento"] for row in departments}) != 19:
        raise ValueError("Se esperan los 19 departamentos sin duplicados.")
    if sum(row["area_km2"] for row in departments) != review["area_terrestre_km2"]:
        raise ValueError("La superficie por departamento no concilia con el total terrestre.")
    # Los valores publicados por departamento suman un habitante más que el total nacional.
    if abs(sum(row["poblacion"] for row in departments) - data["poblacion"]) > 1:
        raise ValueError("La población departamental no concilia con el total publicado.")
    for row in departments:
        location = locations[row["departamento"]]
        row["vinculos"] = location["vinculos"]
        row["vinculos_fp"] = location["fp"]
        row["habitantes_por_km2"] = round(row["poblacion"] / row["area_km2"], 1)
        row["vinculos_por_mil_hab"] = round(1000 * row["vinculos"] / row["poblacion"], 1)
    outside = employment["totales"]["vinculos"] - sum(row["vinculos"] for row in departments)
    if outside != sum(locations[name]["vinculos"] for name in ("Exterior", "Itinerantes", "Sin Clasificar")):
        raise ValueError("La distribución de vínculos por lugar de trabajo no concilia.")
    review["vinculos_fuera_del_cruce"] = outside
    review["personas_por_mil_hab"] = round(1000 * employment["totales"]["personas"] / data["poblacion"], 1)
    data["fuentes"].update(review.pop("fuentes"))
    return review


def build_parliament(data):
    parliament = load_data("parlamento_2025.json")
    expenses = ("remuneraciones_uyu", "funcionamiento_uyu", "inversion_uyu")
    for row in parliament["programas"]:
        row["total_uyu"] = sum(row[field] for field in expenses)
    parliament["unidades"] = [
        {
            **unit,
            "ejecutado_uyu": sum(row["total_uyu"] for row in parliament["programas"]
                                 if row["unidad"] == unit["unidad"]),
        }
        for unit in data["empleo"]["unidades"] if unit["inciso"] == "01"
    ]
    parliament["total_uyu"] = sum(unit["ejecutado_uyu"] for unit in parliament["unidades"])
    spending = next(row for row in data["incisos"] if row["id"] == "01")
    if round(parliament["total_uyu"] / 1000) != spending["ejecutado_miles_uyu"]:
        raise ValueError("La ejecución legislativa debe conciliar entre los tomos I y III.")
    parliament["bancas_total"] = sum(parliament["bancas"].values())
    parliament["habitantes_por_banca"] = round(data["poblacion"] / parliament["bancas_total"])
    parliament["costo_por_habitante_uyu"] = round(parliament["total_uyu"] / data["poblacion"])
    months = parliament["actividad_diputados"]
    totals = {key: sum(row[key] for row in months) for key in months[0] if key != "mes"}
    totals["sesiones_plenario"] = totals["ordinarias"] + totals["extraordinarias"] + totals["solemnes_especiales"]
    totals["registros_comisiones"] = (totals["comisiones_permanentes"] + totals["comisiones_especiales"]
                                      + totals["comisiones_preinvestigadoras"])
    parliament["actividad_diputados_total"] = totals
    requests = parliament["pedidos_acceso"]
    request_ids = {row["id"] for row in requests["pedidos"]}
    states = {"esperando", "prorroga", "respondido", "parcial", "sin_respuesta"}
    if len(request_ids) != len(requests["pedidos"]) or any(row["estado"] not in states for row in requests["pedidos"]):
        raise ValueError("Los pedidos de acceso deben tener número único y un estado válido.")
    if any(not set(topic["pedidos"]) <= request_ids for topic in requests["temas"]):
        raise ValueError("Cada tema debe referir a pedidos de acceso registrados.")
    trips = load_data("misiones_senado.json")
    for key, expected in trips["totales_documento"].items():
        if round(sum(row[key] for row in trips["filas"]), 2) != expected:
            raise ValueError(f"Las misiones del Senado no suman el total del documento en {key}.")
    for row in trips["filas"]:
        if round(row["pasaje"] + row["seguro"] + row["viatico_neto"], 2) != row["total"]:
            raise ValueError(f"La misión {row['n']} no cierra: pasaje + seguro + viático neto.")
    parliament["misiones_senado"] = trips
    parliament["empleo_montevideo"] = [
        row for row in data["empleo"]["organismos"] if row["id"] in ("98-intendencia", "98-junta")
    ]
    data["fuentes"].update(parliament.pop("fuentes"))
    return parliament


def validate(data):
    rows = data["incisos"]
    if len(rows) != 33 or len({row["id"] for row in rows}) != 33:
        raise ValueError("Se esperan las 33 filas presupuestales del cuadro 27 sin duplicados.")
    if data["totales"] != TOTALS or data["poblacion"] != 3_485_931:
        raise ValueError("El total del cuadro 27/28 o la población INE no coincide con la fuente.")
    for row in rows:
        credit = row["credito_miles_uyu"]
        spent = row["ejecutado_miles_uyu"]
        wages = row["remuneraciones_miles_uyu"]
        if not 0 <= spent <= credit or (wages is not None and not 0 <= wages <= spent):
            raise ValueError(f"Valores de ejecución incompatibles en inciso {row['id']}.")
    # La CGN presenta los totales en miles de pesos, con redondeo por fila.
    for field, published in TOTALS.items():
        summed = sum(row[field] or 0 for row in rows)
        if abs(summed - published) > 3:
            raise ValueError(f"El total de {field} difiere del publicado en más de $ 3.000.")
    inisa = next(row for row in rows if row["id"] == "35")
    if (inisa["ejecutado_miles_uyu"], inisa["remuneraciones_miles_uyu"]) != (3_099_536, 2_549_991):
        raise ValueError("La fila de INISA debe cuadrar con el detalle del Tomo I.")
    if data["observacion"]["inciso"] != inisa["id"]:
        raise ValueError("La observación piloto debe estar vinculada al inciso de INISA.")


PEDIDO_ESTADOS = {"por_enviar": "Por enviar", "esperando": "Esperando", "prorroga": "Prórroga",
                  "respondido": "Respondido", "incompleto": "Respuesta incompleta", "vencido": "Vencido sin respuesta"}
ETIQUETAS = {"tcr": "Tribunal de Cuentas", "finanzas": "Finanzas", "promesa": "Promesa pendiente",
             "vigilar": "Promesa a vigilar", "auditoria": "Auditoría", "pedido": "Pedido de auditoría",
             "denuncia": "Denuncia sin respuesta"}


def slug(text):
    import unicodedata
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return "-".join(plain.lower().split())


# Barra de navegación común: la misma en todas las páginas, fija arriba.
BARRA_CSS = """
    @font-face{font-family:"Bebas Neue";src:url(/bebas-neue.woff2) format("woff2");font-display:swap}
    .vm-barra{position:sticky;top:0;z-index:50;background:#010c44;color:#fff;border-bottom:1px solid #1b2a6b;font-family:Inter,system-ui,sans-serif}
    .vm-barra .vm-wrap{width:min(1440px,calc(100% - 2rem));margin:auto;display:flex;align-items:center;gap:1rem;min-height:3.5rem}
    .vm-logo{font-family:"Bebas Neue",Inter,system-ui,sans-serif;font-weight:400;font-size:1.65rem;letter-spacing:.02em;line-height:1;text-decoration:none;white-space:nowrap;color:#f8ecd2}.vm-logo span{color:#4fb4f5}
    /* Identidad del canal de YouTube: títulos en Bebas Neue */
    h1,main h2{font-family:"Bebas Neue",Inter,system-ui,sans-serif;font-weight:400!important;letter-spacing:.01em!important}
    .hero h1{font-size:clamp(3rem,7.5vw,5.6rem)!important;line-height:.92!important;max-width:18ch}
    main h2{font-size:clamp(2.2rem,5vw,3rem)!important;line-height:1}
    .vm-menu{display:flex;gap:.25rem;overflow-x:auto;scrollbar-width:none;margin-left:auto}.vm-menu::-webkit-scrollbar{display:none}
    .vm-menu a{flex:none;color:#fff;text-decoration:none;font-size:.86rem;font-weight:800;padding:.4rem .7rem;border-radius:999px;min-height:2.4rem;box-sizing:border-box;display:inline-flex;align-items:center;white-space:nowrap;border:2px solid var(--c);background:var(--cs)}
    .vm-menu a:hover{background:var(--ch)}.vm-menu a[aria-current]{background:var(--c);color:#111}
    .vm-menu a.vm-sec{border:0;background:none;color:#bbb;font-weight:700;font-size:.8rem;padding:.4rem .35rem}
    .vm-menu a.vm-sec:hover{color:#fff;background:none}.vm-menu a.vm-sec[aria-current]{color:#fff;background:#2a2a2a;border-radius:.3rem}
    .vm-menu{align-items:center;gap:.3rem;padding:.35rem 0}
    html{scroll-padding-top:4rem}
    /* Computadoras y tablets: si los botones no entran en una fila, pasan a una segunda en vez de quedar escondidos */
    @media(min-width:761px){.vm-menu{flex-wrap:wrap;justify-content:flex-end;overflow:visible;row-gap:.35rem}}
    @media(min-width:761px) and (max-width:1340px){.vm-menu a{font-size:.8rem;padding:.35rem .55rem;min-height:2.2rem}.vm-menu a.vm-sec{padding:.35rem .25rem}.vm-esp summary{font-size:.8rem;min-height:2.2rem}.vm-logo{font-size:1.45rem}}
    /* Notebooks: botones un poco más angostos para que el menú entre en una sola fila */
    @media(min-width:1341px) and (max-width:1535px){.vm-menu{gap:.2rem}.vm-menu>a,.vm-menu>details>summary{padding-left:.5rem;padding-right:.5rem}.vm-menu>a.vm-sec{padding-left:.3rem;padding-right:.3rem}}
    /* Celulares: la fila se desliza; una sombra a la derecha avisa que hay más */
    @media(max-width:760px){.vm-barra{background:linear-gradient(to left,rgba(79,180,245,.18),transparent 2.5rem) #010c44}}
    header .top .logo,header .cabecera>a{display:none}header .top{justify-content:flex-start}
    @media(max-width:760px){.vm-barra .vm-wrap{flex-wrap:wrap;gap:0;min-height:0;padding:.45rem 0 0}.vm-menu{margin:0 -1rem;padding:0 1rem .3rem;width:calc(100% + 2rem)}.vm-barra .vm-wrap{position:relative}.vm-esp{position:absolute;top:.35rem;right:0;z-index:2}.vm-logo{font-size:1.4rem;max-width:calc(100% - 7rem);overflow:hidden;text-overflow:ellipsis;padding:.4rem 0 .5rem}.vm-esp summary{min-height:2.1rem;padding:.25rem .7rem;font-size:.82rem}}
"""
BARRA_LINKS = (
    ("informe.html#parlamento", "/informe#parlamento", "Parlamento", "#ffd23f"),
    ("intendencias.html", "/intendencias", "Intendencias", "#3ddc97"),
    ("solaria.html", "/solaria", "Solaria", "#ff8fa0"),
    ("puerto.html", "/puerto", "Puerto", "#ff7a1a"),
    ("ute.html", "/ute", "UTE", "#5ce1e6"),
    ("ancap.html", "/ancap", "ANCAP", "#ff4b2b"),
    ("bps.html", "/bps", "BPS", "#f5b942"),
    ("ose.html", "/ose", "OSE", "#38bdf8"),
    ("asse.html", "/asse", "ASSE", "#2fd9a0"),
    ("especiales", None, "Especiales", None),
    ("informe.html", "/informe", "Gasto del Estado 2025", None),
    ("correcciones", "./#correcciones", "Correcciones", None),
    ("contacto", "mailto:contacto@verdadmilanesa.uy", "Contacto", None),
)

# Los casos son los enlaces con color de la barra (Parlamento a ASSE).
CASOS = tuple(link for link in BARRA_LINKS if link[3])

# Los informes especiales van en un desplegable para que la barra no se amontone.
ESPECIALES = (
    ("movilidad.html", "Informe especial 1", "Auto eléctrico: ¿sí o no?", "#a78bfa"),
    ("transporte.html", "Informe especial 2", "La reforma del transporte", "#a3e635"),
    ("justicia.html", "Informe especial 3", "Justicia penal y seguridad", "#60a5fa"),
    ("estado.html", "Informe especial 4", "Un Estado que rinde", "#2dd4bf"),
    ("hif.html", "Informe especial 5", "HIF: ¿gana o pierde UTE?", "#f0abfc"),
    ("patente.html", "Informe especial 6", "La patente: ¿por qué no baja?", "#fdba74"),
    ("basura.html", "Informe especial 7", "La ciudad que no se limpia", "#d4e157"),
    ("casupa.html", "Informe especial 8", "Casupá: ¿la mejor solución?", "#86efac"),
    ("mercosur.html", "Informe especial 9", "Mercosur: ¿vale la pena seguir?", "#fca5a5"),
    ("ia.html", "Informe especial 10", "La IA: ¿cuánto ahorra?", "#a5b4fc"),
    ("seguridadvial.html", "Informe especial 11", "Tu seguridad puede esperar", "#d4d4d8"),
    ("bolsillo.html", "Informe especial 12", "¿Y el bolsillo pa’ cuándo?", "#ffc94d"),
    ("correo.html", "Informe especial 13", "El Correo: la estampilla la pagás vos", "#ffd9a0"),
    ("ciberseguridad.html", "Informe especial 14", "Hackers con IA: ¿el Estado está preparado?", "#7cf29c"),
    ("playas.html", "Informe especial 15", "¿Me puedo bañar?", "#f6dfa6"),
    ("hamburguesa.html", "Informe especial 16", "La hamburguesa casi suiza", "#ff9d8a"),
)
# Tarjetas de la portada: tema, título, dato y bajada. El estado solo va cuando suma contexto.
ESPECIALES_PORTADA = {
    "movilidad.html": ("c8", "Autos y energía", "$ 37 vs $ 633", "cuestan 100 km en eléctrico y a nafta",
                       "Subsidios, impuestos, lo que recauda el Estado y los gastos fijos de un auto, con números crudos.", None),
    "transporte.html": ("c7", "Transporte", "575 vs 1.544", "millones de dólares: el BRT contra el tranvía",
                        "BRT, tranvía o metro: cuánto cuesta cada uno, cuánto consume y qué dice la demanda real.", None),
    "justicia.html": ("c9", "Justicia", "+13,5 %", "homicidios en 2026, con las cárceles al 120 %",
                      "Delitos, tiempos de la justicia, cárceles, reincidencia y comparación con otros países.", None),
    "estado.html": ("c10", "Gestión pública", "13.500", "personas se van del Estado cada año",
                    "Cómo podría quedar en 2035: menos administración, más tecnología, más inversión y sin despidos.", None),
    "hif.html": ("c11", "Energía", "+US$ 24 M", "por año para UTE, según el gobierno. El borrador daba −US$ 90 M",
                 "Qué se firmó, qué cambió desde el borrador a US$ 45 y qué sigue sin ser público: el precio exacto y el canon que paga HIF.", "Acuerdo firmado"),
    "patente.html": ("c12", "Impuestos", "−5 % y +6 %", "el valor del auto y el dólar en 2026",
                     "Cómo se calcula, cuánto se recauda, en qué se usa y cómo se compara con Brasil, Chile y Argentina.", "Congelada para 2027"),
    "basura.html": ("c13", "Basura", "2.143", "contenedores con más de 5 días sin vaciar",
                    "Quién es responsable por acción u omisión, por qué empeora, las multas que casi no existen y qué funciona en Canelones, Maldonado y afuera.", "Noviembre 2026"),
    "casupa.html": ("c16", "Agua", "118 millones de m³", "de reserva, con 426 ha de monte nativo bajo agua",
                    "Cuánto cuesta de verdad, qué pierden los productores, en qué está el trámite ambiental y qué alternativas hay.", "En debate"),
    "mercosur.html": ("c17", "Economía y comercio", "27 % → 20 %", "de lo que exporta Uruguay va al Mercosur",
                      "Qué nos da, qué nos cuesta, qué pasaría con los precios y las exportaciones si saliéramos y qué dicen los números sobre quedarse.", "En debate"),
    "ia.html": ("c18", "Tecnología y trabajo", "49,8 %", "de las grandes empresas uruguayas usaba IA en 2025, según una estimación",
                "Qué hace y qué no, cuánto ahorraría una empresa, qué empleos están expuestos y qué pasa con el Estado y el BPS.", None),
    "seguridadvial.html": ("c19", "Seguridad vial", "180 → 2.653 días", "lo que daba la ley para reglamentar la seguridad de los 0 km y lo que va al 23/12/2026",
                           "Una ley de 2019 pide control de estabilidad en los autos nuevos y sigue sin reglamentar. Las fechas que pasaron, las motos, los vecinos y el apuro con la conducción automatizada.", "Ya van 7 años"),
    "bolsillo.html": ("c20", "Tarifas y sueldos", "$ 34 de cada $ 100", "del aumento de enero del salario mínimo se irían en la suba de luz, agua, fibra y celular",
                      "El sueldo sube en cuotas y las cuentas, todas juntas, ahora con el boleto. Cuánto se llevan en pesos, qué pasó desde 2019 y una calculadora para tu bolsillo.", "Enero 2027"),
    "correo.html": ("c21", "Correo Uruguayo", "$ 4 millones por día", "perdió el Correo en 2025",
                    "Quién lo paga, la promesa de no necesitar plata del Estado hacia 2020 y lo que salió mal: la planta que esperó, las encomiendas trancadas y los clientes perdidos.", None),
    "ciberseguridad.html": ("c22", "Ciberseguridad", "10 de 244", "organismos públicos informaron que cumplían del todo con el doble factor de acceso",
                            "Empresa por empresa: a quién atacaron, qué mostró cada una y qué no se sabe. El caso del Banco Hipotecario, la plata y lo que cambia con la IA.", "Datos de junio de 2026"),
    "playas.html": ("c23", "Playas de Montevideo y zona metropolitana", "10 de 19", "playas habilitadas de Montevideo tuvieron alguna muestra arriba del límite de bacterias fecales",
                    "Qué dan las mediciones playa por playa, qué pasa con el caño de Punta Carretas, que pierde desde 2003, y qué se está haciendo.", "Del 15/11 al 21/12/2026"),
    "hamburguesa.html": ("c25", "Sueldos y costo de vida", "2 h 50 min", "de trabajo con el salario mínimo para pagar una sola hamburguesa",
                         "En dólares costaba casi lo mismo que en Suiza. Qué queda del salario mínimo después del alquiler, las cuentas de todos los días y la comparación con la región.", "Julio de 2026"),
}
# El informe que va destacado arriba de la grilla de Especiales.
ESPECIAL_DESTACADO = "hamburguesa.html"
NUMEROS = {1: "Un", 2: "Dos", 3: "Tres", 4: "Cuatro", 5: "Cinco", 6: "Seis", 7: "Siete", 8: "Ocho",
           9: "Nueve", 10: "Diez", 11: "Once", 12: "Doce", 13: "Trece", 14: "Catorce", 15: "Quince", 16: "Dieciséis"}


def grilla_especiales():
    """Arma la grilla de Especiales de la portada a partir de ESPECIALES y ESPECIALES_PORTADA."""
    from html import escape
    tarjetas = []
    # Del más nuevo al más viejo; el destacado va primero.
    for pagina, numero, titulo_corto, _ in reversed(ESPECIALES):
        clase, tema, n, que, bajada, estado = ESPECIALES_PORTADA[pagina]
        titulo = {"transporte.html": "La reforma del transporte, en números",
                  "justicia.html": "Justicia penal y seguridad, en números"}.get(pagina, titulo_corto)
        _, modificado = fechas_git(PAGINAS_SEO.get(pagina, ()), None)
        fecha = ("Actualizado el " + "/".join(reversed(modificado.split("-")))) if modificado else "Nuevo"
        num = numero.replace("Informe especial ", "Especial ")
        top = f'<div class="top"><span class="tema">{escape(tema)}</span><span class="num">{num}</span></div>'
        pie = f'<div class="pie"><span class="ir">Leer el informe →</span><span class="fecha">{fecha}</span></div>'
        chip = f'<span class="chip">{escape(estado)}</span>' if estado else ""
        dato = f'<div class="n">{escape(n)}</div><div class="que">{escape(que)}</div>'
        if pagina == ESPECIAL_DESTACADO:
            tarjetas.insert(0,
                f'<a class="caso dest {clase}" href="{sin_html(pagina)}"><div class="izq">{top}'
                f'<span class="marca">Destacado</span><h3>{escape(titulo)}</h3><p>{escape(bajada)}</p>'
                f'{pie}</div><div class="der">{dato}{chip}</div></a>')
        else:
            tarjetas.append(
                f'<a class="caso {clase}" href="{sin_html(pagina)}">{top}<h3>{escape(titulo)}</h3>'
                f'{dato}{chip}{pie}</a>')
    return '<div class="esp">' + "".join(tarjetas) + "</div>"


def franja_ultimo_especial():
    """Franja de arriba de la portada: el último informe de ESPECIALES."""
    from html import escape
    pagina, _, titulo, _ = ESPECIALES[-1]
    tema = ESPECIALES_PORTADA[pagina][1]
    return (f'<a class="ultimo" href="{sin_html(pagina)}"><div class="wrap"><span class="eti">Último informe especial</span>'
            f'<span class="tit">{escape(titulo)}</span><span class="tem">{escape(tema)}</span>'
            '<span class="ir">Leer →</span></div></a>')


ESPECIALES_CSS = """
    .vm-esp{flex:none}
    .vm-esp-panel a.vm-todos{border-left-color:#ffd23f;background:#2a2a2a}.vm-esp-panel a.vm-todos small{color:#ffd23f}
    .vm-esp summary{list-style:none;cursor:pointer;color:#111;background:#fff;font-size:.86rem;font-weight:800;padding:.4rem .8rem;border-radius:999px;min-height:2.4rem;box-sizing:border-box;display:inline-flex;align-items:center;gap:.35rem;white-space:nowrap}
    .vm-esp summary::-webkit-details-marker{display:none}
    .vm-esp[open] summary,.vm-esp summary[aria-current]{background:#ffd23f}
    .vm-esp-panel{position:fixed;top:3.6rem;right:1rem;width:min(320px,calc(100vw - 2rem));max-height:calc(100vh - 5rem);overflow-y:auto;overscroll-behavior:contain;background:#1b1b1b;border:1px solid #333;border-radius:.6rem;padding:.4rem;box-shadow:0 12px 30px rgba(0,0,0,.45);display:flex;flex-direction:column;gap:.3rem;z-index:60}
    .vm-menu .vm-esp-panel a{display:block;flex:none;min-height:0;white-space:normal;color:#fff;text-decoration:none;padding:.45rem .7rem;border:0;border-left:5px solid var(--c);border-radius:.45rem;font-weight:800;font-size:.88rem;line-height:1.25;background:#242424}
    .vm-menu .vm-esp-panel a:hover{background:#2e2e2e}.vm-menu .vm-esp-panel a[aria-current]{background:#2e2e2e;color:#fff}.vm-esp-panel small{display:block;color:var(--c);font-size:.68rem;text-transform:uppercase;letter-spacing:.06em}
    .vm-menu .vm-esp-panel a.vm-todos{border-left-color:#ffd23f;background:#2a2a2a}
    /* Con pantalla ancha, dos columnas para que entren todos sin desplazarse */
    @media(min-width:761px){.vm-esp-panel{display:grid;grid-template-columns:1fr 1fr;width:min(600px,calc(100vw - 2rem))}.vm-esp-panel a.vm-todos{grid-column:1/-1}}
"""
ESPECIALES_JS = ('<script>document.querySelectorAll(".vm-esp,.vm-sub").forEach(function(d){'
                 'function pos(){var p=d.querySelector(".vm-esp-panel"),h=d.closest(".vm-barra").getBoundingClientRect(),'
                 's=d.querySelector("summary").getBoundingClientRect();p.style.top=(h.bottom+6)+"px";p.style.maxHeight=(innerHeight-h.bottom-18)+"px";'
                 'var w=p.offsetWidth,l=Math.min(Math.max(8,s.right-w),innerWidth-w-8);p.style.left=l+"px";p.style.right="auto";}'
                 'd.addEventListener("toggle",function(){if(d.open)pos();});addEventListener("resize",function(){if(d.open)pos();});'
                 'document.addEventListener("click",function(e){if(d.open&&!d.contains(e.target))d.open=false;});'
                 'document.addEventListener("keydown",function(e){if(e.key==="Escape")d.open=false;});'
                 # Con mouse: se abre al pasar por encima y se cierra al salir (con una pausa corta
                 # para poder bajar hasta el panel). En celulares sigue funcionando con toque.
                 'if(matchMedia("(hover:hover) and (pointer:fine)").matches){var t;'
                 'd.addEventListener("mouseenter",function(){clearTimeout(t);d.open=true;});'
                 'd.addEventListener("mouseleave",function(){clearTimeout(t);t=setTimeout(function(){d.open=false;},300);});'
                 'd.querySelector("summary").addEventListener("click",function(e){if(e.detail>0){e.preventDefault();d.open=true;}});}'
                 '});</script>')


# Casos a fondo de intendencias: van en el desplegable de Intendencias de la barra.
# Para sumar uno nuevo alcanza con agregarlo acá (página, nombre, bajada y color del caso).
CASOS_INTENDENCIAS = (
    ("cerrolargo.html", "Caso Cerro Largo", "9 de cada 10 compras revisadas, sin competencia", "#3ddc97"),
    ("salto.html", "Caso Salto", "US$ 60 millones para tapar deudas", "#ff8c1a"),
    ("sanjose.html", "Caso San José", "70 contratos sin concurso", "#ff4f7b"),
)

# Páginas de un caso que cuelgan de una sección de la barra (se marca esa sección).
SECCION_DE = {p: "intendencias.html" for p, *_ in CASOS_INTENDENCIAS}

INTENDENCIAS_CSS = """
    .vm-sub{flex:none}.vm-sub summary{list-style:none;cursor:pointer;color:#fff;font-size:.86rem;font-weight:800;padding:.4rem .7rem;border-radius:999px;min-height:2.4rem;box-sizing:border-box;display:inline-flex;align-items:center;gap:.35rem;white-space:nowrap;border:2px solid var(--c);background:var(--cs)}
    .vm-sub summary::-webkit-details-marker{display:none}.vm-sub summary:hover{background:var(--ch)}.vm-sub summary[aria-current],.vm-sub[open] summary{background:var(--c);color:#111}
    @media(min-width:761px){.vm-esp-panel.vm-int-panel{display:flex;width:min(380px,calc(100vw - 2rem))}}
    @media(min-width:761px) and (max-width:1340px){.vm-sub summary{font-size:.8rem;padding:.35rem .55rem;min-height:2.2rem}}
    .vm-int-panel .vm-tit{margin:.45rem .3rem .1rem;font-size:.68rem;text-transform:uppercase;letter-spacing:.08em;color:#9aa3c7;font-weight:800}
    .vm-menu .vm-int-panel a[aria-current]{outline:2px solid var(--c)}
"""


def poner_barra(public, page):
    """Agrega la barra común a una página ya generada."""
    links = []
    seccion = SECCION_DE.get(page, page)
    for key, href, text, color in BARRA_LINKS:
        current = ' aria-current="page"' if key == seccion else ""
        if key == "intendencias.html":
            r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
            estilo = f' style="--c:{color};--cs:rgba({r},{g},{b},.16);--ch:rgba({r},{g},{b},.32)"'
            marca = ' aria-current="page"'
            items = (f'<a class="vm-todos" href="{href}" style="--c:{color}"{marca if page == key else ""}>'
                     '<small>Datos 2022, fichas y transparencia</small>Las 19 intendencias</a>'
                     '<p class="vm-tit">Casos a fondo</p>'
                     + "".join(f'<a href="{sin_html(p)}" style="--c:{c}"{marca if p == page else ""}><small>{n}</small>{t}</a>'
                               for p, n, t, c in CASOS_INTENDENCIAS))
            links.append(f'<details class="vm-sub"{estilo}><summary{current}>{text} '
                         f'<span aria-hidden="true">▾</span></summary><div class="vm-esp-panel vm-int-panel">{items}</div></details>')
            continue
        if key == "especiales":
            marca = ' aria-current="page"'
            dentro = marca if any(p == page for p, *_ in ESPECIALES) else ""
            items = "".join(
                f'<a href="{sin_html(p)}" style="--c:{c}"{marca if p == page else ""}><small>{n}</small>{t}</a>'
                for p, n, t, c in ESPECIALES)
            items = '<a class="vm-todos" href="/#especiales" style="--c:#fff"><small>Portada</small>Todos los especiales</a>' + items
            links.append(f'<details class="vm-esp"><summary{dentro}>{text} '
                         f'<span aria-hidden="true">▾</span></summary><div class="vm-esp-panel">{items}</div></details>')
            continue
        if color:
            r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
            estilo = f' style="--c:{color};--cs:rgba({r},{g},{b},.16);--ch:rgba({r},{g},{b},.32)"'
            links.append(f'<a href="{href}"{current}{estilo}>{text}</a>')
        else:
            links.append(f'<a class="vm-sec" href="{href}"{current}>{text}</a>')
    html = (f'<header class="vm-barra"><div class="vm-wrap"><a class="vm-logo" href="./">La verdad de la <span>milanesa</span></a>'
            f'<nav class="vm-menu" aria-label="Casos">{"".join(links)}</nav></div></header>'
            # En celulares, la fila de casos se desliza hasta dejar centrado el caso abierto.
            '<script>(function(){var a=document.querySelector(".vm-menu > a[aria-current], .vm-menu > .vm-sub > summary[aria-current]");'
            'if(a){if(a.tagName==="SUMMARY")a=a.parentNode;var m=a.parentNode;'
            'm.scrollLeft=a.offsetLeft-m.offsetLeft-(m.clientWidth-a.offsetWidth)/2;}})();</script>'
            + ESPECIALES_JS)
    path = public / page
    text = path.read_text(encoding="utf-8")
    if "vm-barra" in text:
        return
    if text.count("</style>") < 1 or text.count("<body>") != 1:
        raise ValueError(f"No se pudo agregar la barra a {page}.")
    text = text.replace("</style>", BARRA_CSS + ESPECIALES_CSS + INTENDENCIAS_CSS + "  </style>", 1)
    if "<!-- BARRA -->" in text:
        text = text.replace("<!-- BARRA -->", html, 1)
    else:
        text = text.replace("<body>", "<body>\n  " + html, 1)
    path.write_text(text, encoding="utf-8")


def es_num(value, decimals=1):
    """Formatea como Intl.NumberFormat("es-UY"): punto de miles, coma decimal, sin ceros sobrantes."""
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(str(value)).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    entero, _, dec = f"{q:f}".partition(".")
    signo = "-" if entero.startswith("-") else ""
    entero = entero.lstrip("-")
    grupos = []
    while entero:
        grupos.insert(0, entero[-3:])
        entero = entero[:-3]
    dec = dec.rstrip("0")
    return signo + ".".join(grupos) + ("," + dec if dec else "")


def build_portada(public, data):
    """Genera index.html con las cifras ya escritas en el HTML (sin depender de JavaScript)."""
    from decimal import Decimal, ROUND_HALF_UP
    from html import escape
    half = lambda v: int(Decimal(str(v)).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    millions = lambda v: es_num(half(v / 1_000_000))
    millions_one = lambda v: es_num(half(v / 100_000) / 10)
    parliament = data["parlamento"]
    total = parliament["total_uyu"]
    per_seat = total / parliament["bancas_total"]
    projects = parliament["cohorte_cepp"]
    passes = parliament["pases_en_comision"]
    fuentes = data["fuentes"]
    objection = "/informe?aporte=parlamento-2025&amp;tipo=correccion#aportes"
    facts = [
        ("$ " + millions(per_seat) + " millones", False, "por banca, por año",
         f"Todo el gasto del Poder Legislativo dividido entre sus {parliament['bancas_total']} bancas "
         f"({parliament['bancas']['senadores_electos']} senadores, Vicepresidencia y {parliament['bancas']['diputados']} diputados). "
         f"Unos $ {millions_one(per_seat / 12)} millones por mes.",
         "CGN · Tomo III", fuentes["gasto_legislativo"]["url"] + "#page=640", "oficial"),
        (f"{es_num(projects['parlamento_aprobados'])} de {es_num(projects['parlamento_presentados'])}", True,
         "proyectos de legisladores aprobados",
         f"Período {projects['periodo']}. Del Poder Ejecutivo: {es_num(projects['ejecutivo_aprobados'])} "
         f"aprobados de {es_num(projects['ejecutivo_presentados'])}.",
         "CEPP", fuentes["actividad_cepp"]["url"], "vía prensa"),
        (es_num(passes["diputados_vigentes"] + passes["senado_vigentes"]), False, "funcionarios en pase en comisión",
         f"{es_num(passes['diputados_vigentes'])} en Diputados y {es_num(passes['senado_vigentes'])} en el Senado, a "
         f"{passes['corte']}. Cobran del organismo de origen. Y "
         f"{es_num(passes['diputados_en_tramite'] + passes['senado_en_tramite'])} más en trámite.",
         "La Mañana", fuentes["pases_legislativos"]["url"], "prensa"),
    ]
    golpes = "".join(
        f'<article class="golpe"><div class="{"n r" if red else "n"}">{escape(n)}</div><div class="t">{escape(t)}</div>'
        f'<p class="c">{escape(c)}</p><div class="acciones"><a href="{escape(url)}" rel="noopener">Fuente: {escape(src)}<span class="tipo">{tipo}</span></a>'
        f'<a class="obj" href="{objection}">⚑ Objetar</a></div></article>'
        for n, red, t, c, src, url, tipo in facts)
    waiting = sum(1 for row in parliament["pedidos_acceso"]["pedidos"] if row["estado"] in ("esperando", "prorroga"))
    states = {"recibida": "Recibida", "en_revision": "En revisión", "aceptada": "Aceptada", "rechazada": "Rechazada"}
    if data["correcciones"]:
        erratas = '<div class="tabla"><table><thead><tr><th scope="col">Fecha</th><th scope="col">Dato objetado</th><th scope="col">Estado</th><th scope="col">Resultado</th></tr></thead><tbody>' + "".join(
            f'<tr><td>{"/".join(reversed(fix["fecha"].split("-")))}</td><td>{escape(fix["dato"])}</td>'
            f'<td><span class="st {fix["estado"]}">{states[fix["estado"]]}</span></td><td>{escape(fix.get("resultado") or "—")}</td></tr>'
            for fix in data["correcciones"]) + "</tbody></table></div>"
    else:
        erratas = ""
    n_fix = len(data["correcciones"])
    pending = sum(1 for fix in data["correcciones"] if fix["estado"] in ("recibida", "en_revision"))
    import datetime
    values = {
        "PARL_TOTAL": f"$ {millions(total)} millones",
        "PARL_DIA": f"$ {millions_one(total / 365)} millones",
        "EJERCICIO": str(data["ejercicio"]),
        "GOLPES": golpes,
        "ESTADO_PARLAMENTO": (f"Esperando {waiting} pedido" + ("s" if waiting > 1 else "")) if waiting else "Publicado",
        "ERRATAS_N": "1 objeción" if n_fix == 1 else f"{n_fix} objeciones",
        "ERRATAS_TABLA": erratas,
        "CASOS_N": str(len(CASOS)),
        "CASOS_PAL": NUMEROS[len(CASOS)],
        "ESP_N": str(len(ESPECIALES)),
        "ESP_PAL": NUMEROS[len(ESPECIALES)].lower(),
        "ESPECIALES_GRID": grilla_especiales(),
        "ULTIMO_ESPECIAL": franja_ultimo_especial(),
        "PENDIENTES_N": str(pending),
        "ACTUALIZADO": datetime.date.today().strftime("%d/%m/%Y"),
    }
    page = (ROOT / "web" / "portada.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        if page.count("{{" + key + "}}") < 1:
            raise ValueError(f"La portada debe tener un solo marcador {key}.")
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin reemplazar en la portada.")
    (public / "index.html").write_text(page, encoding="utf-8")


def build_intendencias(public):
    """Genera intendencias.html y sus CSV desde datos/intendencias_2022.json."""
    from html import escape
    data = load_data("intendencias_2022.json")
    deps = data["departamentos"]
    if len(deps) != 19 or len({d["departamento"] for d in deps}) != 19:
        raise ValueError("Tienen que estar los 19 departamentos, sin repetir.")
    for d in deps:
        for h in d["hallazgos"]:
            if h["tipo"] not in ETIQUETAS or not h.get("url") or not h.get("fuente"):
                raise ValueError(f"Hallazgo sin tipo válido o sin fuente en {d['departamento']}.")
    totals = data["totales_2022"]
    for key, field in (("gasto_ejecutado_miles_uyu", "gasto_ejecutado_2022_miles_uyu"),
                       ("remuneraciones_miles_uyu", "remuneraciones_2022_miles_uyu"),
                       ("ingresos_nacionales_miles_uyu", "ingresos_nacionales_2022_miles_uyu")):
        if sum(d[field] for d in deps) != totals[key]:
            raise ValueError(f"El total {key} no coincide con la suma de los 19 departamentos.")

    num = lambda n: f"{n:,.0f}".replace(",", ".")
    mill = lambda miles: num(round(miles / 1000))
    pct = lambda x: f"{x:.1f}".replace(".", ",")
    rows = []
    for d in sorted(deps, key=lambda x: -x["gasto_por_habitante_uyu"]):
        dif = d["diferencia_ingreso_gasto_2022_miles_uyu"]
        rows.append(
            f'<tr><td><a href="#{slug(d["departamento"])}">{escape(d["departamento"])}</a></td>'
            f'<td class="n">{mill(d["gasto_ejecutado_2022_miles_uyu"])}</td>'
            f'<td class="n"><b>{num(d["gasto_por_habitante_uyu"])}</b></td>'
            f'<td class="n"><span class="bar" style="--w:{d["pct_remuneraciones"]}%"></span>{pct(d["pct_remuneraciones"])} %</td>'
            f'<td class="n">{pct(d["pct_ingreso_nacional"])} %</td>'
            f'<td class="n{" neg" if dif < 0 else ""}">{"+" if dif > 0 else ""}{mill(dif)}</td></tr>')
    cards = []
    for d in deps:
        sid = slug(d["departamento"])
        t = data["transparencia"]["intai"]["intendencias"]
        t = next(x for x in t if x["departamento"] == d["departamento"])
        nden = sum(1 for r in data["transparencia"]["uaip"]["resoluciones"] if r["departamento"] == d["departamento"])
        transp_line = (f'<p class="transp">Transparencia 2024: '
                       + (f'<b>{t["puntaje_2024"]:.2f}</b> de 1 (puesto {t["posicion_2024"]})'.replace(".", ",", 1)
                          if t["respondio_2024"] else '<b class="cero">no respondió el índice</b>')
                       + f' · Denuncias que le dio la razón la UAIP desde 2025: <b>{nden}</b></p>')
        items = "".join(
            f'<li class="h {h["tipo"]}"><span class="tag">{ETIQUETAS[h["tipo"]]}</span><p>{escape(h["texto"])}</p>'
            f'<small><a href="{escape(h["url"])}" target="_blank" rel="noopener">{escape(h["fuente"])}</a> · {escape(h["solidez"])}</small></li>'
            for h in d["hallazgos"]) or '<li class="h vacio"><p>Sin hallazgos verificados todavía. Si tenés un documento oficial, aportalo.</p></li>'
        cards.append(
            f'<article class="ficha" id="{sid}"><header><h3>{escape(d["departamento"])}</h3>'
            f'<span class="est {"ok" if d["hallazgos"] else "rel"}">{d["estado"]}</span></header>'
            f'<div class="mini"><div><b>$ {mill(d["gasto_ejecutado_2022_miles_uyu"])} M</b><span>gasto 2022</span></div>'
            f'<div><b>{pct(d["pct_remuneraciones"])} %</b><span>en sueldos</span></div>'
            f'<div><b>{pct(d["pct_ingreso_nacional"])} %</b><span>plata nacional</span></div></div>{transp_line}<ul>{items}</ul>'
            f'<div class="acciones">'
            + (f'<a class="caso" href="{escape(d["caso"])}">Ver el caso completo →</a>' if d.get("caso") else "")
            + f'<a class="obj" href="/informe?aporte=intendencia-{sid}&amp;tipo=correccion#aportes">⚑ Objetar un dato</a>'
            f'<a href="/informe?aporte=intendencia-{sid}&amp;tipo=opinion#aportes">Aportar información</a></div></article>')
    pedidos = data["pedidos_acceso"]
    # Transparencia: índice de la UAIP y denuncias resueltas contra cada intendencia.
    transp = data["transparencia"]
    intai = {t["departamento"]: t for t in transp["intai"]["intendencias"]}
    if set(intai) != {d["departamento"] for d in deps}:
        raise ValueError("El INTAI tiene que traer las 19 intendencias con el mismo nombre que los departamentos.")
    denuncias = {}
    for r in transp["uaip"]["resoluciones"]:
        denuncias.setdefault(r["departamento"], []).append(r)
    p3 = lambda x: f"{x:.2f}".replace(".", ",")
    transp_rows = []
    for t in sorted(intai.values(), key=lambda x: (-x["puntaje_2024"], x["departamento"])):
        dep = t["departamento"]
        res = denuncias.get(dep, [])
        sil = sum(1 for r in res if r["tipo"] == "silencio positivo")
        estado = (f'<b>{p3(t["puntaje_2024"])}</b>' if t["respondio_2024"]
                  else '<b class="cero">0 · no respondió</b>')
        hist = " / ".join(p3(v) for v in (t["puntaje_2023"], t["puntaje_2022"]))
        links = " ".join(f'<a href="{escape(r["url"])}" target="_blank" rel="noopener" title="{escape(r["tipo"])} · {r["fecha"]}">{r["numero"]}</a>' for r in res)
        transp_rows.append(
            f'<tr><td><a href="#{slug(dep)}">{escape(dep)}</a></td><td class="n">{estado}</td>'
            f'<td class="n">{t["posicion_2024"]}.º</td><td class="n">{hist}</td>'
            f'<td class="n{" neg" if res else ""}">{len(res)}</td><td class="n">{sil}</td>'
            f'<td class="res">{links or "—"}</td></tr>')
    no_resp = [t["departamento"] for t in intai.values() if not t["respondio_2024"]]
    nunca = [t["departamento"] for t in intai.values()
             if t["puntaje_2024"] == 0 and t["puntaje_2023"] == 0 and t["puntaje_2022"] == 0]
    pedido_rows = "".join(
        f'<tr><td>{escape(p["intendencia"])}</td><td>{p["id"] or "—"}</td><td>{p["fecha_envio"] or "—"}</td>'
        f'<td>{p["vencimiento"] or "—"}</td><td><span class="estado-pedido">{PEDIDO_ESTADOS[p["estado"]]}</span></td></tr>'
        for p in pedidos["pedidos"])
    top = sorted(deps, key=lambda x: -x["pct_ingreso_nacional"])[:2]
    notas = [
        "Montos en pesos corrientes de cada año.",
        "“Por habitante” divide el gasto 2022 por la población proyectada a 2025 (INE): es una aproximación.",
        "“Diferencia” compara lo recaudado con lo ejecutado en el año. No es el déficit acumulado oficial.",
        "Los municipios entran en el gasto de la intendencia solo donde la rendición los abre como programa.",
        "Las denuncias de partidos se muestran marcadas como tales hasta verificarlas con documentos oficiales.",
    ]
    values = {
        "ANIO": "2022", "TOTAL_M": mill(totals["gasto_ejecutado_miles_uyu"]),
        "PCT_REM": str(round(100 * totals["remuneraciones_miles_uyu"] / totals["gasto_ejecutado_miles_uyu"])),
        "PCT_INV": str(round(100 * totals["inversiones_miles_uyu"] / totals["gasto_ejecutado_miles_uyu"])),
        "PCT_NAC": pct(100 * totals["ingresos_nacionales_miles_uyu"] / totals["ingresos_miles_uyu"]),
        "TOP_NAC": f'{top[0]["departamento"]} y {top[1]["departamento"]}',
        "TOP_NAC_PCT": str(int(min(t["pct_ingreso_nacional"] for t in top))),
        "RANKING": "".join(rows), "FICHAS": "".join(cards),
        "PEDIDOS": pedido_rows, "PEDIDOS_NOTA": escape(pedidos["nota"]),
        "TRANSP_ROWS": "".join(transp_rows), "N_NO_RESP": str(len(no_resp)),
        "NO_RESP": escape(", ".join(sorted(no_resp))), "NUNCA": escape(", ".join(sorted(nunca))),
        "N_DENUNCIAS": str(len(transp["uaip"]["resoluciones"])),
        "N_SILENCIO": str(sum(1 for r in transp["uaip"]["resoluciones"] if r["tipo"] == "silencio positivo")),
        "INTAI_URL": escape(transp["intai"]["fuente"]["url"]), "UAIP_URL": escape(transp["uaip"]["fuente"]["url"]),
        "UAIP_REF": escape(transp["uaip"]["fuente"]["referencia"]), "CATALOGO": escape(transp["catalogo_saip"]),
        "NOTAS": "".join(f"<li>{n}</li>" for n in notas),
        "FUENTE_URL": data["fuentes"]["opp"]["url"], "FUENTE_NOMBRE": escape(data["fuentes"]["opp"]["nombre"]),
        "CONSULTADO": "/".join(reversed(data["consultado"].split("-"))),
    }
    page = (ROOT / "web" / "intendencias.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin completar en intendencias.template.html.")
    (public / "intendencias.html").write_text(page, encoding="utf-8")
    write_csv(public, "intendencias_2022.csv",
              [{k: v for k, v in d.items() if k not in ("hallazgos", "caso")} for d in deps])
    write_csv(public, "intendencias_hallazgos.csv",
              [{"departamento": d["departamento"], **h} for d in deps for h in d["hallazgos"]])
    write_csv(public, "pedidos_acceso_intendencias.csv", pedidos["pedidos"])
    write_csv(public, "intendencias_transparencia_intai.csv", transp["intai"]["intendencias"])
    write_csv(public, "intendencias_denuncias_uaip.csv", transp["uaip"]["resoluciones"])
    return data["consultado"]


def build_puerto(public):
    """Genera puerto.html y sus CSV desde datos/puerto.json."""
    from html import escape
    data = load_data("puerto.json")
    serie = data["anp"]["serie"]
    anios = [r["anio"] for r in serie]
    if anios != list(range(2015, 2026)):
        raise ValueError("La serie de la ANP tiene que ir de 2015 a 2025, un año por fila.")
    tipos = {"oficial", "prensa", "gremial", "partido"}
    for item in data["golpes"] + data["concesiones"] + data["obras"]:
        if item["tipo"] not in tipos or not item["url"].startswith("https://"):
            raise ValueError("Cada dato del puerto necesita un tipo válido y una URL https.")
    for nombre, url, tipo in data["fuentes"]:
        if tipo not in tipos or not url.startswith("https://"):
            raise ValueError(f"Fuente mal cargada: {nombre}")
    comp = data["comparacion"]
    for key in ("teu_2024", "cppi_2025", "cppi_2024"):
        if len(comp[key]) != 7 or "Montevideo" not in [p for p, _ in comp[key]]:
            raise ValueError(f"{key} tiene que traer los siete puertos, Montevideo incluido.")

    def tag(tipo, url=None):
        if url:
            return f'<a class="tag t-{tipo}" href="{escape(url)}" target="_blank" rel="noopener">{tipo}</a>'
        return f'<span class="tag t-{tipo}">{tipo}</span>'

    def millones(v):
        return "—" if v is None else f"{v:,.0f}".replace(",", ".")

    obj = '<a class="obj" href="/informe?aporte=puerto-2026&amp;tipo=correccion#aportes">⚑ Objetar</a>'
    golpes = "".join(
        f'<div class="golpe"><b>{escape(g["valor"])}</b><span>{escape(g["texto"])}</span>'
        f'<div class="acc"><a href="{escape(g["url"])}" target="_blank" rel="noopener">{escape(g["fuente"])} · {g["tipo"]}</a>{obj}</div></div>'
        for g in data["golpes"])

    # Gráfico de barras agrupadas: resultado, inversiones y Rentas Generales.
    W, H, L, R, T, B, top = 900, 340, 60, 10, 14, 34, 4500
    cw = (W - L - R) / len(serie)
    bw = cw / 4.2
    y = lambda v: T + (H - T - B) * (1 - v / top)
    svg = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Resultado, inversiones y transferencias de la ANP 2015-2025, en millones de pesos">']
    for g in range(0, top + 1, 1000):
        svg.append(f'<line x1="{L}" x2="{W-R}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="#e3dccb"/>'
                   f'<text x="{L-8}" y="{y(g)+4:.1f}" font-size="11" text-anchor="end" fill="#5a5a5a">{millones(g)}</text>')
    for i, r in enumerate(serie):
        x0 = L + i * cw + cw * .14
        for j, (k, color) in enumerate((("resultado", "#123552"), ("inversiones", "#ff7a1a"), ("rentas_generales", "#2e9e6a"))):
            x = x0 + j * bw
            v = r[k]
            if v is None:
                svg.append(f'<rect x="{x:.1f}" y="{y(0)-3:.1f}" width="{bw-2:.1f}" height="3" fill="#ccc"/>')
            else:
                svg.append(f'<rect x="{x:.1f}" y="{y(v):.1f}" width="{bw-2:.1f}" height="{y(0)-y(v):.1f}" fill="{color}">'
                           f'<title>{r["anio"]} · $ {millones(v)} M</title></rect>')
        svg.append(f'<text x="{L+i*cw+cw/2:.1f}" y="{H-12}" font-size="12" text-anchor="middle">{r["anio"]}</text>')
    svg.append("</svg>")

    tabla = "".join(
        f'<tr><td>{r["anio"]}</td><td class="n">{millones(r["ingresos"])}</td><td class="n">{millones(r["resultado"])}</td>'
        f'<td class="n">{millones(r["inversiones"])}</td><td class="n">{millones(r["rentas_generales"])}</td>'
        f'<td class="n">{r["funcionarios"]}</td><td>{tag("oficial", r["fuente"])}</td></tr>' for r in serie)
    conc = "".join(
        f'<tr><td><b>{escape(c["operador"])}</b></td><td>{escape(c["actividad"])}</td><td>{escape(c["hasta"])}</td>'
        f'<td>{escape(c["dato"])}</td><td>{tag(c["tipo"], c["url"])}</td></tr>' for c in data["concesiones"])
    paros = "".join(
        f'<div class="hito"><div class="f">{escape(p["fecha"])}</div><p>{escape(p["texto"])}</p>'
        + " ".join(f'{tag(t, u)} <small>{escape(n)}</small>' for n, u, t in p["fuentes"]) + "</div>"
        for p in data["paros"])

    def barras(rows, maximo):
        return "".join(
            f'<div class="fila{" mvd" if n == "Montevideo" else ""}"><span>{escape(n)}</span>'
            f'<div class="b" style="width:{v / maximo * 100:.1f}%"></div><span class="v">{millones(v)}</span></div>'
            for n, v in rows)

    mvd = "".join(f'<tr><td>{a}</td><td class="n">{p}</td><td class="n">{t or "más de 400"}</td></tr>'
                  for a, p, t in comp["montevideo_cppi"])
    obras = "".join(
        f'<div class="obra"><h3>{escape(o["nombre"])}</h3><div class="m">{escape(o["monto"])}</div><p>{escape(o["texto"])}</p>'
        f'<div class="acc">{tag(o["tipo"], o["url"])}'
        + (f' {tag(o["tipo2"], o["url2"])}' if o.get("url2") else "")
        + (f' <span class="tag t-pend">{escape(o["pendiente"])}</span>' if o["pendiente"] else "") + "</div></div>"
        for o in data["obras"])
    fuentes = "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(n)}</a> {tag(t)}</li>'
                      for n, u, t in data["fuentes"])
    values = {
        "GOLPES": golpes, "GRAFICO": "".join(svg), "TABLA_ANP": tabla, "CONCESIONES": conc,
        "CONC_NOTA": escape(data["concesiones_nota"]), "CONC_URL": escape(data["concesiones_url"]), "PAROS": paros,
        "TEU": barras(comp["teu_2024"], max(v for _, v in comp["teu_2024"])), "TEU_URL": escape(comp["teu_url"]),
        "CPPI25": barras(comp["cppi_2025"], 403), "CPPI25_URL": escape(comp["cppi_2025_url"]),
        "CPPI24_URL": escape(comp["cppi_2024_url"]), "MVD_CPPI": mvd, "OBRAS": obras, "FUENTES": fuentes,
        "PENDIENTES": "".join(f"<li>{escape(p)}</li>" for p in data["pendientes"]),
        "CONSULTADO": "/".join(reversed(data["consultado"].split("-"))),
    }
    page = (ROOT / "web" / "puerto.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin completar en puerto.template.html.")
    (public / "puerto.html").write_text(page, encoding="utf-8")
    write_csv(public, "puerto_anp_2015_2025.csv", serie)
    write_csv(public, "puerto_comparacion.csv", [
        {"puerto": n, "teu_2024": dict(comp["teu_2024"])[n], "cppi_2025_puesto": dict(comp["cppi_2025"])[n],
         "cppi_2024_puesto": dict(comp["cppi_2024"])[n]} for n, _ in comp["teu_2024"]])
    write_csv(public, "puerto_fuentes.csv", [{"fuente": n, "url": u, "tipo": t} for n, u, t in data["fuentes"]])


def build_ute(public):
    """Genera ute.html y sus CSV desde datos/ute.json."""
    from html import escape
    data = load_data("ute.json")
    serie = data["serie"]
    if [r["anio"] for r in serie] != list(range(2015, 2026)):
        raise ValueError("La serie de UTE tiene que ir de 2015 a 2025, un año por fila.")
    tipos = {"oficial", "prensa"}
    for item in data["golpes"] + data["escenarios"] + data["cuestionado"]:
        if item["tipo"] not in tipos or not item["url"].startswith("https://"):
            raise ValueError("Cada dato de UTE necesita un tipo válido y una URL https.")
    for nombre, url, tipo in data["fuentes"]:
        if tipo not in tipos or not url.startswith("https://"):
            raise ValueError(f"Fuente mal cargada: {nombre}")
    if abs(sum(v for _, v in data["gastos_2025"]) - 60911.3) > 0.1:
        raise ValueError("Los costos de 2025 de UTE tienen que sumar $ 60.911,3 millones.")

    def tag(tipo, url=None):
        if url:
            return f'<a class="tag t-{tipo}" href="{escape(url)}" target="_blank" rel="noopener">{tipo}</a>'
        return f'<span class="tag t-{tipo}">{tipo}</span>'

    def millones(v):
        return f"{v:,.0f}".replace(",", ".")

    obj = '<a class="obj" href="/informe?aporte=ute-2026&amp;tipo=correccion#aportes">⚑ Objetar</a>'
    golpes = "".join(
        f'<div class="golpe"><b>{escape(g["valor"])}</b><span>{escape(g["texto"])}</span>'
        f'<div class="acc"><a href="{escape(g["url"])}" target="_blank" rel="noopener">{escape(g["fuente"])} · {g["tipo"]}</a>{obj}</div></div>'
        for g in data["golpes"])

    # Gráfico de barras agrupadas: resultado, inversiones y pago a Rentas Generales.
    W, H, L, R, T, B, top = 900, 340, 60, 10, 14, 34, 18000
    cw = (W - L - R) / len(serie)
    bw = cw / 4.2
    y = lambda v: T + (H - T - B) * (1 - v / top)
    svg = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Resultado, inversiones y pagos a Rentas Generales de UTE 2015-2025, en millones de pesos">']
    for g in range(0, top + 1, 3000):
        svg.append(f'<line x1="{L}" x2="{W-R}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="#e3dccb"/>'
                   f'<text x="{L-8}" y="{y(g)+4:.1f}" font-size="11" text-anchor="end" fill="#5a5a5a">{millones(g)}</text>')
    for i, r in enumerate(serie):
        x0 = L + i * cw + cw * .14
        for j, (k, color) in enumerate((("resultado", "#35275e"), ("inversiones", "#0f8a99"), ("rentas_generales", "#2e9e6a"))):
            x, v = x0 + j * bw, r[k]
            svg.append(f'<rect x="{x:.1f}" y="{y(v):.1f}" width="{bw-2:.1f}" height="{y(0)-y(v):.1f}" fill="{color}">'
                       f'<title>{r["anio"]} · $ {millones(v)} M</title></rect>')
        svg.append(f'<text x="{L+i*cw+cw/2:.1f}" y="{H-12}" font-size="12" text-anchor="middle">{r["anio"]}</text>')
    svg.append("</svg>")

    tabla = "".join(
        f'<tr><td>{r["anio"]}</td><td class="n">{millones(r["ingresos"])}</td><td class="n">{millones(r["resultado"])}</td>'
        f'<td class="n">{millones(r["inversiones"])}</td><td class="n">{millones(r["rentas_generales"])}</td>'
        f'<td class="n">{es_num(r["funcionarios"], 0)}</td><td>{tag("oficial", r["fuente"])}</td></tr>' for r in serie)
    fondo = "".join(
        f'<div class="hito"><div class="f">{escape(p["fecha"])}</div><p>{escape(p["texto"])}</p>'
        + " ".join(f'{tag(t, u)} <small>{escape(n)}</small>' for n, u, t in p["fuentes"]) + "</div>"
        for p in data["fondo"])

    def barras(rows, destacado):
        maximo = max(v for _, v in rows)
        return "".join(
            f'<div class="fila{" mvd" if n == destacado else ""}"><span>{escape(n)}</span>'
            f'<div class="b" style="width:{v / maximo * 100:.1f}%"></div><span class="v">{millones(v)}</span></div>'
            for n, v in rows)

    def tarjetas(rows):
        return "".join(
            f'<div class="obra"><h3>{escape(o["nombre"])}</h3><div class="m">{escape(o["monto"])}</div><p>{escape(o["texto"])}</p>'
            + (f'<div class="acc">{tag(o["tipo"], o["url"])}'
               + (f' {tag(o["tipo2"], o["url2"])}' if o.get("url2") else "")
               + (f' <span class="tag t-pend">{escape(o["pendiente"])}</span>' if o.get("pendiente") else "") + "</div>" if o.get("url") else "")
            + "</div>" for o in rows)

    region = []
    for c in data["comparacion"]["cuentas"]:
        if not 1 <= c["puesto"] <= c["de"]:
            raise ValueError(f"Puesto de UTE fuera de rango en {c['cuenta']}.")
        simple = (f'<br><small>Con tarifa {"residencial" if c["cuenta"].startswith("R") else "general"} simple: '
                  f'{c["ute_simple"]} (puesto {c["puesto_simple"]} de {c["de"]})</small>') if c.get("ute_simple") else ""
        region.append(
            f'<tr><td><b>{escape(c["nombre"])}</b> <small>({c["cuenta"]})</small></td><td>{escape(c["consumo"])}</td>'
            f'<td class="n"><b>{c["ute"]}</b><br><small>{escape(c["ute_tarifa"])}</small></td>'
            f'<td class="n"><b>{c["puesto"]} de {c["de"]}</b>{simple}</td>'
            f'<td class="n">{escape(c["mas_barata"])}</td><td class="n">{escape(c["mas_cara"])}</td></tr>')
    region = "".join(region)
    values = {
        "GOLPES": golpes, "GRAFICO": "".join(svg), "TABLA": tabla, "FONDO": fondo, "OBJ": obj,
        "RG_TOTAL": millones(sum(r["rentas_generales"] for r in serie)),
        "PLIEGO": "".join(f'<tr><td>{escape(c)}</td><td class="n">{escape(p)}</td></tr>' for c, p in data["pliego"]),
        "PLIEGO_URL": escape(data["pliego_url"]),
        "AJUSTES": "".join(f'<tr><td>{a}</td><td class="n">{escape(u)}</td><td class="n">{escape(i)}</td><td>{tag("oficial", d)}</td></tr>'
                           for a, u, i, d in data["ajustes"]),
        "IPC_URL": escape(data["ipc_url"]), "FACTURAS": tarjetas(data["facturas"]),
        "GASTOS": barras(data["gastos_2025"], "Compra de energía"), "PRECIOS": barras(data["precios_compra"], "Salto Grande"),
        "EEFF25_URL": escape(serie[-1]["fuente"]), "UCU_URL": escape(data["ucu_url"]),
        "PERDIDAS": "".join(f'<tr><td>{a}</td><td class="n">{escape(d)}</td><td class="n">{escape(t)}</td></tr>' for a, d, t in data["perdidas"]),
        "PERDIDAS_URL": escape(data["perdidas_url"]),
        "ESCENARIOS": tarjetas(data["escenarios"]), "CUESTIONADO": tarjetas(data["cuestionado"]),
        "URSEA_URL": escape(next(u for n, u, _ in data["fuentes"] if n.startswith("URSEA"))),
        "PENDIENTES": "".join(f"<li>{escape(p)}</li>" for p in data["pendientes"]),
        "REGION": region, "REGION_URL": escape(data["comparacion"]["url"]), "PPA": escape(data["comparacion"]["ppa"]),
        "FUENTES": "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(n)}</a> {tag(t)}</li>' for n, u, t in data["fuentes"]),
        "CONSULTADO": "/".join(reversed(data["consultado"].split("-"))),
    }
    page = (ROOT / "web" / "ute.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin completar en ute.template.html.")
    (public / "ute.html").write_text(page, encoding="utf-8")
    write_csv(public, "ute_2015_2025.csv", serie)
    write_csv(public, "ute_fuentes.csv", [{"fuente": n, "url": u, "tipo": t} for n, u, t in data["fuentes"]])


def build_ancap(public):
    """Genera ancap.html y sus CSV desde datos/ancap.json."""
    from html import escape
    data = load_data("ancap.json")
    tipos = {"oficial", "prensa", "terceros", "parte", "propio"}
    for item in data["golpes"] + data["escenarios"]:
        if item["tipo"] not in tipos or (item["tipo"] != "propio" and not item.get("url", "").startswith("https://")):
            raise ValueError("Cada dato de ANCAP necesita un tipo válido y, salvo los cálculos propios, una URL https.")
    for nombre, url, tipo in data["fuentes"]:
        if tipo not in tipos or not url.startswith("https://"):
            raise ValueError(f"Fuente mal cargada: {nombre}")
    for litro in data["litros"]:
        if abs(sum(v for _, v, _ in litro["partes"]) - litro["precio"]) > 0.011:
            raise ValueError(f"Las partes del litro de {litro['nombre']} no suman su precio.")
    if [r["anio"] for r in data["resultados"]] != list(range(2012, 2026)):
        raise ValueError("Los resultados de ANCAP tienen que ir de 2012 a 2025, un año por fila.")
    fuentes = {n: u for n, u, _ in data["fuentes"]}

    def tag(tipo, url=None, texto=None):
        texto = texto or {"propio": "cálculo propio"}.get(tipo, tipo)
        if url:
            return f'<a class="tag t-{tipo}" href="{escape(url)}" target="_blank" rel="noopener">{escape(texto)}</a>'
        return f'<span class="tag t-{tipo}">{escape(texto)}</span>'

    def pesos(v):
        return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def entero(v):
        return f"{v:,.0f}".replace(",", ".")

    obj = '<a class="obj" href="/informe?aporte=ancap-2026&amp;tipo=correccion#aportes">⚑ Objetar</a>'
    golpes = "".join(
        f'<div class="golpe{" big" if g.get("destacado") else ""}"><b>{escape(g["valor"])}</b><span>{escape(g["texto"])}</span>'
        f'<div class="acc"><a href="{escape(g["url"])}" target="_blank" rel="noopener">{escape(g["fuente"])} · {g["tipo"]}</a>{obj}</div></div>'
        for g in data["golpes"])

    colores = {"prod": "#16403f", "log": "#3f7d78", "bio": "#5f9e4f", "imp": "#ff4b2b", "imp2": "#c9302c",
               "fac": "#ffb627", "tasa": "#444", "dist": "#8a8a8a"}
    def impuestos(litro):
        # Impuestos que quedan en el precio real: IMESI, CO2 y tasas son fijos; el IVA se recalcula sobre el precio real.
        fijos = sum(v for n, v, _ in litro["partes"] if n in ("IMESI", "Impuesto al CO2", "Tasas", "Fideicomiso del boleto"))
        iva = litro["real"] * 22 / 122 if any(n == "IVA" for n, _, _ in litro["partes"]) else 0
        return fijos + iva

    litros = []
    for litro in data["litros"]:
        total = litro["precio"]
        seg = "".join(
            f'<div style="width:{v / total * 100:.2f}%;background:{colores[c]}" title="{escape(n)}: $ {pesos(v)}">'
            f'{"$ " + pesos(v) if v / total > .07 else ""}</div>' for n, v, c in litro["partes"])
        ref = "".join(f'<span><i style="background:{colores[c]}"></i>{escape(n)}: $ {pesos(v)} ({v / total * 100:.0f} %)</span>'
                      for n, v, c in litro["partes"])
        real = litro["real"]
        litros.append(f'<div class="litro"><div class="tit"><span>{escape(litro["nombre"])}</span><span>$ {pesos(total)}</span></div>'
                      f'<div class="pila" role="img" aria-label="Composición del precio de {escape(litro["nombre"])}">{seg}</div><div class="ref">{ref}</div>'
                      f'<p class="real">Precio real en el surtidor en noviembre de 2026: <b>$ {pesos(real)}</b>, $ {pesos(total - real)} menos que la referencia. '
                      f'Los impuestos eran el {impuestos(litro) / real * 100:.0f} % de lo que se pagaba.</p></div>')

    escenarios = "".join(
        f'<div class="obra esc{" hoy" if e.get("hoy") else ""}"><h3>{escape(e["nombre"])}</h3><div class="m">{escape(e["monto"])}</div>'
        f'<div class="usd">{escape(e["usd"])}</div><p>{escape(e["texto"])}</p><div class="acc">{tag(e["tipo"], e.get("url"))}</div></div>'
        for e in data["escenarios"])

    def barras(rows, maximo=2.4):  # noqa: E306
        return "".join(
            f'<div class="fila{" mvd" if n == "Uruguay" else " prom" if n.startswith("Promedio") else ""}"><span>{escape(n)}</span>'
            f'<div class="b" style="width:{v / maximo * 100:.1f}%"></div><span class="v">{pesos(v)}</span></div>' for n, v in rows)

    # Gráfico de barras: resultado neto por año, en millones de dólares.
    serie = data["resultados"]
    W, H, L, R, T, B, mx, mn = 900, 360, 50, 10, 16, 34, 200, -350
    cw = (W - L - R) / len(serie)
    bw = cw * .62
    y = lambda v: T + (H - T - B) * (mx - v) / (mx - mn)
    svg = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Resultado neto de ANCAP 2012-2025, en millones de dólares">']
    for g in range(-300, 201, 100):
        svg.append(f'<line x1="{L}" x2="{W-R}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="{"#111" if g == 0 else "#e3dccb"}"/>'
                   f'<text x="{L-8}" y="{y(g)+4:.1f}" font-size="11" text-anchor="end" fill="#5a5a5a">{g}</text>')
    for i, r in enumerate(serie):
        v = r["usd_millones"]
        x = L + i * cw + (cw - bw) / 2
        top, alto = (y(v), y(0) - y(v)) if v >= 0 else (y(0), y(v) - y(0))
        etiqueta = f"{v:g}".replace(".", ",")
        svg.append(f'<rect x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{alto:.1f}" fill="{"#2e9e6a" if v >= 0 else "#ff4b2b"}">'
                   f'<title>{r["anio"]}: US$ {etiqueta} M</title></rect>'
                   f'<text x="{x + bw / 2:.1f}" y="{top - 5 if v >= 0 else top + alto + 13:.1f}" font-size="11" font-weight="700" text-anchor="middle">{etiqueta}</text>'
                   f'<text x="{x + bw / 2:.1f}" y="{H-12}" font-size="12" text-anchor="middle">{r["anio"]}</text>')
    xc = L + 4 * cw + cw / 2
    svg.append(f'<text x="{xc:.1f}" y="{y(165):.1f}" font-size="11" text-anchor="middle" fill="#16403f" font-weight="800">Capitalización</text>'
               f'<text x="{xc:.1f}" y="{y(165) + 13:.1f}" font-size="11" text-anchor="middle" fill="#16403f" font-weight="800">US$ 622 M</text></svg>')

    estado = "".join(
        f'<tr><td>{r["anio"]}</td><td class="n">{entero(r["ingresos"])}</td><td class="n"><b>{entero(r["impuestos_dgi"])}</b></td>'
        f'<td class="n">{r["ganancias_giradas"]}</td><td class="n">{escape(r["contribucion_fiscal"])}</td></tr>' for r in data["estado"])

    def dif(ref, real):
        v = round(real - ref, 2)
        if v == 0:
            return '<td class="n" style="color:#5a5a5a">0,00</td>'
        return f'<td class="n" style="color:{"#c9302c" if v > 0 else "#2e9e6a"}">{"+" if v > 0 else "−"} {pesos(abs(v))}</td>'

    brecha = "".join(
        f'<tr><td>{r["mes"]}</td><td class="n">{pesos(r["nafta_ref"])}</td><td class="n">{pesos(r["nafta_real"])}</td>{dif(r["nafta_ref"], r["nafta_real"])}'
        f'<td class="n">{pesos(r["gasoil_ref"])}</td><td class="n">{pesos(r["gasoil_real"])}</td>{dif(r["gasoil_ref"], r["gasoil_real"])}'
        f'<td>{tag("oficial", r["fuente"])}{(" " + tag("prensa", r["fuente_real"])) if r.get("fuente_real") else ""}</td></tr>' for r in data["brecha_2026"])

    values = {
        "BRECHA": brecha,
        "GOLPES": golpes, "LITROS": "".join(litros), "ESCENARIOS": escenarios, "OBJ": obj,
        "TC": f"{data['tipo_cambio']:.3f}".replace(".", ","),
        "NAFTA_REGION": barras(data["nafta_region"]), "GASOIL_REGION": barras(data["gasoil_region"]),
        "GRAFICO": "".join(svg), "ESTADO": estado,
        "URSEA_URL": escape(next(u for n, u in fuentes.items() if n.startswith("URSEA"))),
        "DECRETO_URL": escape(next(u for n, u in fuentes.items() if n.startswith("Poder Ejecutivo · Decreto"))),
        "UCU_URL": escape(next(u for n, u in fuentes.items() if n.startswith("UCU"))),
        "CEPP_URL": escape(next(u for n, u in fuentes.items() if n.startswith("CEPP"))),
        "GPPG_URL": escape(next(u for n, u in fuentes.items() if n.startswith("GlobalPetrolPrices · Nafta"))),
        "GPPD_URL": escape(next(u for n, u in fuentes.items() if n.startswith("GlobalPetrolPrices · Gasoil"))),
        "PVP_URL": escape(next(u for n, u in fuentes.items() if n.startswith("URSEA · Precios"))),
        "PENDIENTES": "".join(f"<li>{escape(p)}</li>" for p in data["pendientes"]),
        "FUENTES": "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(n)}</a> {tag(t)}</li>' for n, u, t in data["fuentes"]),
        "CONSULTADO": "/".join(reversed(data["consultado"].split("-"))),
    }
    page = (ROOT / "web" / "ancap.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin completar en ancap.template.html.")
    (public / "ancap.html").write_text(page, encoding="utf-8")
    write_csv(public, "ancap_resultados_2012_2025.csv", serie)
    write_csv(public, "ancap_estado_2021_2025.csv", data["estado"])
    write_csv(public, "ancap_litro_2026.csv", [{"combustible": l["nombre"], "componente": n, "pesos_por_litro": v,
                                               "precio_total": l["precio"]} for l in data["litros"] for n, v, _ in l["partes"]])
    write_csv(public, "ancap_fuentes.csv", [{"fuente": n, "url": u, "tipo": t} for n, u, t in data["fuentes"]])


def build_transporte(public):
    """Genera transporte.html y sus CSV desde datos/transporte.json."""
    from html import escape
    data = load_data("transporte.json")
    names = {"oficial": "oficial", "prensa": "prensa", "parte": "fuente de parte", "terceros": "terceros", "propio": "cálculo propio"}
    tag = lambda t: f'<span class="tag t-{t}">{names[t]}</span>'
    values = {
        "OBJ": '<a class="obj" href="/informe?aporte=transporte-2026&amp;tipo=correccion#aportes">⚑ Objetar</a>',
        "PENDIENTES": "".join(f"<li>{escape(p)}</li>" for p in data["pendientes"]),
        "FUENTES": "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(n)}</a> {tag(t)}</li>' for n, u, t in data["fuentes"]),
        "CONSULTADO": "/".join(reversed(data["consultado"].split("-"))),
    }
    page = (ROOT / "web" / "transporte.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin completar en transporte.template.html.")
    (public / "transporte.html").write_text(page, encoding="utf-8")
    write_csv(public, "transporte_comparacion.csv", data["comparacion"])
    write_csv(public, "transporte_fuentes.csv", [{"fuente": n, "url": u, "tipo": t} for n, u, t in data["fuentes"]])


def build_movilidad(public):
    """Genera movilidad.html (Informe especial 1) y sus CSV desde datos/movilidad.json."""
    from html import escape
    data = load_data("movilidad.json")
    names = {"oficial": "oficial", "prensa": "prensa", "gremial": "gremial", "terceros": "terceros", "propio": "cálculo propio"}
    tag = lambda t: f'<span class="tag t-{t}">{names[t]}</span>'
    values = {
        "OBJ": '<a class="obj" href="/informe?aporte=movilidad-2026&amp;tipo=correccion#aportes">⚑ Objetar</a>',
        "PENDIENTES": "".join(f"<li>{escape(p)}</li>" for p in data["pendientes"]),
        "FUENTES": "".join(f'<li><a href="{escape(sin_html(u))}"{"" if u.endswith((".html",)) or "#" in u and not u.startswith("http") else " target=\"_blank\" rel=\"noopener\""}>{escape(n)}</a> {tag(t)}</li>' for n, u, t in data["fuentes"]),
        "CONSULTADO": "/".join(reversed(data["consultado"].split("-"))),
    }
    page = (ROOT / "web" / "movilidad.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin completar en movilidad.template.html.")
    (public / "movilidad.html").write_text(page, encoding="utf-8")
    write_csv(public, "movilidad_costos.csv", data["costos"])
    write_csv(public, "movilidad_estado.csv", data["estado"])
    write_csv(public, "movilidad_fuentes.csv", [{"fuente": n, "url": u, "tipo": t} for n, u, t in data["fuentes"]])


def build_justicia(public):
    """Genera justicia.html (Informe especial 3) y sus CSV desde datos/justicia.json."""
    from html import escape
    data = load_data("justicia.json")
    names = {"oficial": ("oficial", "oficial"), "prensa": ("prensa", "prensa"), "internacional": ("terceros", "internacional")}
    tag = lambda t: f'<span class="tag t-{names[t][0]}">{names[t][1]}</span>'
    values = {
        "OBJ": '<a class="obj" href="/informe?aporte=justicia-2026&amp;tipo=correccion#aportes">⚑ Objetar</a>',
        "PENDIENTES": "".join(f"<li>{escape(p)}</li>" for p in data["pendientes"]),
        "FUENTES": "".join(f'<li><a href="{escape(u)}" target="_blank" rel="noopener">{escape(n)}</a> {tag(t)}</li>' for n, u, t in data["fuentes"]),
        "CONSULTADO": "/".join(reversed(data["consultado"].split("-"))),
    }
    page = (ROOT / "web" / "justicia.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin completar en justicia.template.html.")
    (public / "justicia.html").write_text(page, encoding="utf-8")
    write_csv(public, "justicia_indicadores.csv", data["indicadores"])
    write_csv(public, "justicia_carceles.csv", data["carceles"])
    write_csv(public, "justicia_fuentes.csv", [{"fuente": n, "url": u, "tipo": t} for n, u, t in data["fuentes"]])



def build_estado(public):
    """Genera estado.html (Informe especial 4) y sus CSV desde datos/estado.json."""
    from html import escape
    data = load_data("estado.json")
    names = {"oficial": ("oficial", "oficial"), "prensa": ("prensa", "prensa"), "internacional": ("terceros", "internacional"), "propio": ("propio", "sitio")}
    tag = lambda t: f'<span class="tag t-{names[t][0]}">{names[t][1]}</span>'
    values = {
        "OBJ": '<a class="obj" href="/informe?aporte=estado-2026&amp;tipo=correccion#aportes">⚑ Objetar</a>',
        "PENDIENTES": "".join(f"<li>{escape(p)}</li>" for p in data["pendientes"]),
        "FUENTES": "".join(f'<li><a href="{escape(sin_html(u))}" target="_blank" rel="noopener">{escape(n)}</a> {tag(t)}</li>' for n, u, t in data["fuentes"]),
        "CONSULTADO": "/".join(reversed(data["consultado"].split("-"))),
    }
    page = (ROOT / "web" / "estado.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin completar en estado.template.html.")
    (public / "estado.html").write_text(page, encoding="utf-8")
    write_csv(public, "estado_escenarios.csv", data["escenarios"])
    write_csv(public, "estado_fuentes.csv", [{"fuente": n, "url": u, "tipo": t} for n, u, t in data["fuentes"]])


def build_hif():
    """CSV del Informe especial 5 (HIF Global). La página es estática: web/hif.html."""
    data = load_data("hif.json")
    public = ROOT / "publico"
    write_csv(public, "hif_sensibilidad.csv", data["sensibilidad"])
    write_csv(public, "hif_fuentes.csv", [{"fuente": n, "url": u, "tipo": t} for n, u, t in data["fuentes"]])


def build_patente(public):
    """Genera patente.html (Informe especial 6) y sus CSV desde datos/patente.json."""
    from html import escape
    data = load_data("patente.json")
    names = {"oficial": ("oficial", "oficial"), "prensa": ("prensa", "prensa"), "terceros": ("terceros", "terceros"),
             "internacional": ("terceros", "internacional"), "propio": ("propio", "sitio")}
    tag = lambda t: f'<span class="tag t-{names[t][0]}">{names[t][1]}</span>'
    origen = {"oficial": '<span class="tag t-oficial">oficial</span>', "cálculo propio": '<span class="tag t-propio">cálculo propio</span>'}

    def pct(value, signo=True):
        if value is None:
            return "no publicado"
        texto = es_num(abs(value), 2) + " %"
        if not signo:
            return texto
        return ("+" if value > 0 else "−" if value < 0 else "") + texto

    parametros = "".join(
        f'<tr><td><b>{p["patente"]}</b></td>'
        f'<td class="n">{"$ " + es_num(p["dolar_referencia"], 3) if p["dolar_referencia"] else "—"}</td>'
        f'<td class="n">{pct(p["variacion_dolar_pct"]) if p["dolar_referencia"] else "—"}</td>'
        f'<td class="n">{pct(p["variacion_tabla_usd_pct"]) if p["dolar_referencia"] else "—"}</td>'
        f'<td class="n"><b>{"igual a 2026" if p["patente"] == 2027 else "≈ " + pct(p["variacion_patente_pct"]) if p["variacion_patente_pct"] is not None else "no publicado"}</b></td>'
        f'<td class="n">{pct(p["ipc_pct"], False) if p["ipc_pct"] is not None else "—"}</td></tr>'
        for p in data["parametros"])
    ejemplo = "".join(
        f'<tr{" class=\"total\"" if e["concepto"].startswith("Patente anual") else ""}><td>{escape(e["concepto"])}</td>'
        f'<td>{escape(e["cuenta"])}</td><td class="n">{escape(e["valor"])}</td><td>{origen[e["origen"]]}</td></tr>'
        for e in data["ejemplo"])
    comparacion = "".join(
        f'<tr{" class=\"total\"" if c["lugar"] == "Uruguay" else ""}><td>{escape(c["lugar"])}</td><td>{escape(c["impuesto"])}</td>'
        f'<td>{escape(c["tasa"])}</td><td>{escape(c["base"])}</td>'
        f'<td class="n">US$ {es_num(c["auto_usd_12800"], 0)}</td><td class="n">{es_num(c["pct_del_valor"])} %</td></tr>'
        for c in data["comparacion"])
    values = {
        "OBJ": '<a class="obj" href="/informe?aporte=patente-2026&amp;tipo=correccion#aportes">⚑ Objetar</a>',
        "PARAMETROS": parametros,
        "EJEMPLO": ejemplo,
        "COMPARACION": comparacion,
        "PENDIENTES": "".join(f"<li>{escape(p)}</li>" for p in data["pendientes"]),
        "FUENTES": "".join(f'<li><a href="{escape(sin_html(u))}" target="_blank" rel="noopener">{escape(n)}</a> {tag(t)}</li>' for n, u, t in data["fuentes"]),
        "CONSULTADO": "/".join(reversed(data["consultado"].split("-"))),
    }
    page = (ROOT / "web" / "patente.template.html").read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    if "{{" in page:
        raise ValueError("Quedó un marcador sin completar en patente.template.html.")
    (public / "patente.html").write_text(page, encoding="utf-8")
    write_csv(public, "patente_parametros.csv", data["parametros"])
    write_csv(public, "patente_calculos.csv", data["ejemplo"])
    write_csv(public, "patente_comparacion.csv", data["comparacion"])
    write_csv(public, "patente_fuentes.csv", [{"fuente": n, "url": u, "tipo": t} for n, u, t in data["fuentes"]])


# Para Google: de qué archivos sale cada página, para saber cuándo cambió.
PAGINAS_SEO = {
    "informe.html": ("web/index.template.html", "datos/2025.json"),
    "intendencias.html": ("web/intendencias.template.html", "datos/intendencias_2022.json"),
    "solaria.html": ("web/solaria.html",),
    "puerto.html": ("web/puerto.template.html", "datos/puerto.json"),
    "ute.html": ("web/ute.template.html", "datos/ute.json"),
    "ancap.html": ("web/ancap.template.html", "datos/ancap.json"),
    "movilidad.html": ("web/movilidad.template.html", "datos/movilidad.json"),
    "transporte.html": ("web/transporte.template.html", "datos/transporte.json"),
    "justicia.html": ("web/justicia.template.html", "datos/justicia.json"),
    "estado.html": ("web/estado.template.html", "datos/estado.json"),
    "hif.html": ("web/hif.html", "datos/hif.json"),
    "patente.html": ("web/patente.template.html", "datos/patente.json"),
    "basura.html": ("web/basura.html",),
    "bps.html": ("web/bps.html",),
    "ose.html": ("web/ose.html",),
    "casupa.html": ("web/casupa.html",),
    "mercosur.html": ("web/mercosur.html",),
    "cerrolargo.html": ("web/cerrolargo.html",),
    "salto.html": ("web/salto.html",),
    "sanjose.html": ("web/sanjose.html",),
    "ia.html": ("web/ia.html",),
    "seguridadvial.html": ("web/seguridadvial.html",),
    "bolsillo.html": ("web/bolsillo.html",),
    "correo.html": ("web/correo.html",),
    "ciberseguridad.html": ("web/ciberseguridad.html",),
    "playas.html": ("web/playas.html",),
    "hamburguesa.html": ("web/hamburguesa.html",),
    "asse.html": ("web/asse.html",),
}


def fechas_git(archivos, defecto):
    """Primera y última fecha de commit de los archivos (AAAA-MM-DD). Sin git, usa la fecha por defecto."""
    primeras, ultimas = [], []
    for archivo in archivos:
        try:
            log = subprocess.run(["git", "log", "--format=%cs", "--", archivo], cwd=ROOT,
                                 capture_output=True, text=True, check=True).stdout.split()
        except (OSError, subprocess.CalledProcessError):
            log = []
        if log:
            ultimas.append(log[0])
            primeras.append(log[-1])
    return (min(primeras) if primeras else defecto), (max(ultimas) if ultimas else defecto)


def poner_datos_estructurados(public, page, publicado, modificado):
    """Agrega a la página los datos que Google usa para mostrarla como nota (schema.org Article)."""
    path = public / page
    text = path.read_text(encoding="utf-8")
    if '"@type":"Article"' in text:
        return

    def meta(patron):
        m = re.search(patron, text)
        if not m:
            raise ValueError(f"Falta un dato para Google en {page}: {patron}")
        return html.unescape(m.group(1))

    titulo = meta(r"<title>([^<]*)</title>").replace(" · La verdad de la milanesa", "")
    datos = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": titulo,
        "description": meta(r'<meta name="description" content="([^"]*)"'),
        "image": meta(r'<meta property="og:image" content="([^"]*)"'),
        "datePublished": f"{publicado}T00:00:00-03:00",
        "dateModified": f"{modificado}T00:00:00-03:00",
        "inLanguage": "es-UY",
        "mainEntityOfPage": f"{SITE}/{page.removesuffix('.html')}",
        "author": {"@type": "Organization", "name": "La verdad de la milanesa", "url": f"{SITE}/"},
        "publisher": {"@type": "Organization", "name": "La verdad de la milanesa", "url": f"{SITE}/",
                      "logo": {"@type": "ImageObject", "url": f"{SITE}/favicon.svg"}},
    }
    bloque = ('  <script type="application/ld+json">'
              + json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
              + "</script>\n</head>")
    if text.count("</head>") != 1:
        raise ValueError(f"No se pudieron agregar los datos para Google a {page}.")
    path.write_text(text.replace("</head>", bloque, 1), encoding="utf-8")


def main():
    data = load_data("2025.json")
    validate(data)
    spending = load_data("estructura_gasto_2025.json")
    data["estructura_gasto"] = spending
    data["empleo"] = build_employment(data, spending)
    data["optimizacion"] = build_optimization(data)
    data["ingresos_y_territorio"] = build_income_and_territory(data)
    data["parlamento"] = build_parliament(data)
    corrections = load_data("correcciones.json")["correcciones"]
    for row in corrections:
        if row.get("estado") not in CORRECTION_STATES or not row.get("fecha") or not row.get("dato"):
            raise ValueError("Cada corrección necesita fecha, dato objetado y un estado válido.")
    data["correcciones"] = sorted(corrections, key=lambda row: row["fecha"], reverse=True)
    data["fuentes"]["onsc_pdf"] = {
        "nombre": "ONSC · Informe original en PDF",
        "url": "https://www.gub.uy/oficina-nacional-servicio-civil/sites/oficina-nacional-servicio-civil/files/documentos/publicaciones/Informe_Vinculos_2025.pdf",
        "referencia": "Tabla 7, cuadros 1, 5 y 6, y tablas 19, 48 y 50."
    }
    data["fuentes"]["escalafones"] = {
        "nombre": "IMPO · Ley 15.809, art. 28",
        "url": "https://www.impo.com.uy/bases/leyes/15809-1986/28",
        "referencia": "Definiciones de los escalafones C, P y Q."
    }
    data["fuentes"]["fiscal"] = {
        "nombre": "MEF · Exposición de Motivos, Rendición 2025",
        "url": "https://presupuestonacional.gub.uy/sites/default/files/2026-07/Exposici%C3%B3n%20de%20Motivos_R2025.pdf",
        "referencia": "Cierre fiscal Gobierno Central-BPS, págs. 42–43."
    }
    public = ROOT / "publico"
    public.mkdir(exist_ok=True)
    write_csv(public, "ejecucion_2025.csv", data["incisos"])
    employment = data["empleo"]
    by_organism = []
    for row in employment["organismos"]:
        record = {key: value for key, value in row.items() if key != "escalafones"}
        record.update({f"escalafon_{key}": value for key, value in row["escalafones"].items()})
        by_organism.append(record)
    write_csv(public, "dotacion_por_organismo_2025.csv", by_organism)
    write_csv(public, "balances_institucionales_2025.csv", spending["balances_institucionales"])
    write_csv(public, "costos_de_conduccion_identificados_2025.csv", data["optimizacion"]["costos_politicos_identificados"])
    review = data["ingresos_y_territorio"]
    write_csv(public, "ingresos_presupuestales_2025.csv", review["ingresos"])
    write_csv(public, "empleo_y_poblacion_departamental_2025.csv", review["departamentos"])
    write_csv(public, "gasto_parlamento_2025.csv", data["parlamento"]["programas"])
    write_csv(public, "actividad_diputados_2025.csv", data["parlamento"]["actividad_diputados"])
    write_csv(public, "pedidos_acceso_parlamento.csv", data["parlamento"]["pedidos_acceso"]["pedidos"])
    write_csv(public, "misiones_senado_2025_2026.csv", data["parlamento"]["misiones_senado"]["filas"])
    if data["parlamento"]["pedidos_acceso"]["gasto_por_banca"]:
        write_csv(public, "gasto_por_banca_2025.csv", data["parlamento"]["pedidos_acceso"]["gasto_por_banca"])
    for key in ("unidades", "territorios", "municipios", "entidades_relacionadas"):
        write_csv(public, f"empleo_{key}_2025.csv", employment[key])
    write_csv(public, "tribunal_muestra_2025.csv", [
        {key: row.get(key) for key in ("resolucion", "fecha", "expediente", "inciso", "organismo",
                                      "concepto", "monto_involucrado_uyu", "base_monto", "motivo",
                                      "normas", "estado", "perjuicio_acreditado_uyu", "url")}
        for row in data["optimizacion"]["observaciones"]
    ])
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    # La portada se arma con las cifras ya escritas; el informe completo sigue usando los datos embebidos.
    build_portada(public, data)
    template = (ROOT / "web" / "index.template.html").read_text(encoding="utf-8")
    if template.count("<!-- DATOS_2025 -->") != 1:
        raise ValueError("La plantilla index.template.html debe tener un marcador de datos.")
    (public / "informe.html").write_text(template.replace("<!-- DATOS_2025 -->", payload), encoding="utf-8")
    # Páginas que no dependen de los datos de 2025: se copian tal cual.
    for page in STATIC_PAGES:
        (public / page).write_text((ROOT / "web" / page).read_text(encoding="utf-8"), encoding="utf-8")
    build_intendencias(public)
    build_puerto(public)
    build_ute(public)
    build_ancap(public)
    build_transporte(public)
    build_movilidad(public)
    build_justicia(public)
    build_estado(public)
    build_hif()
    build_patente(public)
    for name in COPY_FILES:
        (public / name).write_text((ROOT / "web" / name).read_text(encoding="utf-8"), encoding="utf-8")
    for page in ("index.html", "informe.html", "intendencias.html", "solaria.html", "puerto.html", "ute.html", "ancap.html", "transporte.html", "movilidad.html", "justicia.html", "estado.html", "hif.html", "patente.html", "basura.html", "bps.html", "ose.html", "casupa.html", "mercosur.html", "cerrolargo.html", "salto.html", "sanjose.html", "ia.html", "seguridadvial.html", "bolsillo.html", "correo.html", "ciberseguridad.html", "playas.html", "hamburguesa.html", "asse.html"):
        poner_barra(public, page)
    (public / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    fechas = {page: fechas_git(fuentes, data["consultado"]) for page, fuentes in PAGINAS_SEO.items()}
    for page, (publicado, modificado) in fechas.items():
        poner_datos_estructurados(public, page, publicado, modificado)
    portada = max(modificado for _, modificado in fechas.values())
    urls = "".join(f"  <url><loc>{SITE}/{page.removesuffix('.html')}</loc><lastmod>{fechas[page][1] if page else portada}</lastmod></url>\n"
                   for page in ("", *PAGINAS_SEO))
    (public / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                        f"{urls}</urlset>\n", encoding="utf-8")
    print("Validados 33 incisos y rubros, 84 organismos y 270 unidades. Generados la portada, el informe, las 19 intendencias, el puerto, UTE, ANCAP, el transporte, el BPS, OSE, los informes especiales de movilidad eléctrica, justicia, Estado optimizado, HIF, patente de rodados, basura en Montevideo, la represa de Casupá, el Mercosur, la IA, la seguridad vial, las tarifas contra los sueldos, el Correo, la ciberseguridad, las playas y la hamburguesa, los casos Cerro Largo, Salto, San José y ASSE y los CSV.")


if __name__ == "__main__":
    main()
