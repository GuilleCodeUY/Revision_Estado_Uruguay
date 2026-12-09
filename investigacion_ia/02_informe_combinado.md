# Informe especial — La inteligencia artificial en Uruguay
## Qué hace, qué no hace, cuánto ahorraría una empresa y qué le puede pasar al empleo, al Estado y al BPS

La Verdad de la Milanesa · **Versión combinada Claude + ChatGPT**, verificada con fuentes · Corte: 09/12/2026
Números en pesos uruguayos (\$U) o dólares (US\$). Tipo de cambio supuesto para las cuentas: **\$U 40 por dólar**.

**Cómo leer las etiquetas:**
- **[HECHO]**: dato oficial, académico o de la empresa proveedora, verificado.
- **[ENCUESTA]**: resultado de una encuesta (vale lo que vale su muestra).
- **[ESTUDIO]**: estimación de un centro de estudios o consultora; es un modelo, no un hecho.
- **[PRENSA]**: lo informa la prensa citando una fuente.
- **[CÁLCULO]**: cuenta nuestra con datos públicos.
- **[SUPUESTO]**: número elegido para un ejemplo; cambialo por el de tu empresa.
- **[HIPÓTESIS]**: efecto probable, no comprobado.
- **[OPINIÓN]**: lo dice un columnista o actor del sector.
- **[SIN VERIFICAR]**: lo trajo una sola IA y no se pudo confirmar.

**Qué no hace este informe:** no recomienda una marca, no predice cuántos empleos se van a perder y no mide el impacto en el PIB. Los casos X e Y son ejemplos con supuestos a la vista, no promesas de ahorro.

---

## RESUMEN EJECUTIVO

1. **Uruguay es el que más usa IA en la región, pero lejos de los países ricos.**
   - Las **empresas** uruguayas que usan IA son el **16,5%** (promedio regional: 9,1%). Entre las **grandes** son el **49,8%**, y entre las **pequeñas**, el **12,2%** [ESTUDIO, CEPAL-CENIA, ILIA 2026].
   - Las **personas:** el 41,8% la usa para cosas personales y el 20% la usa seguido en el trabajo [ENCUESTA].
2. **Casi todo es uso "por las suyas":** el 66% de los que la usan en el trabajo empezó por su cuenta. Solo el **3,7%** usa una versión paga y el **59%** dice que su empresa no tiene estrategia.
3. **Las empresas todavía no ven la plata:** solo el **6%** de los CEO uruguayos ganó ingresos extra con IA (30% en el mundo) [ENCUESTA, PwC].
4. **Empleo (CERES, dic-2026):**
   - **604.000** trabajadores están en ocupaciones con exposición media o alta a la IA, pero en la mayoría la IA **ayuda** más de lo que **reemplaza**.
   - Donde predomina el **reemplazo** hay unos **125.000**, de los cuales **90.000** son **administrativos**.
5. **Estado:** CERES calcula que **38.000** funcionarios hacen tareas que la IA podría sustituir. Propone no reponer esos puestos durante tres años, aprovechando las **13.000** salidas anuales. **Es una propuesta, no un plan aprobado.**
6. **Caso X (pyme de 20 administrativos):** las licencias cuestan ≈ **\$U 192.000 al año**. Si cada empleado ahorra **2,5 horas por semana**, el tiempo liberado vale ≈ **\$U 1.050.000 al año**, unas 4 veces lo que cuesta.
7. **Caso Y (gran empresa de 500 empleados):** si la IA permite necesitar un 10% menos de puestos, el ahorro neto sería del orden de **US\$ 900.000 al año**. Con un 5%, ronda los **US\$ 340.000**.
8. **La trampa:** horas ahorradas no son pesos ahorrados. Solo se vuelven plata si la empresa **vende más con la misma gente**, **no repone vacantes** o **recorta personal**. Y los errores de la IA tienen costo.
9. **Nueva regla en 2026:** la URCDP obliga a explicar cómo los sistemas automáticos puntúan a las personas (empleados, clientes, crédito). El plazo para adaptarse vence el **18 de mayo de 2027**.

---

## 1. Qué es (sin humo)

Herramientas como ChatGPT, Gemini, Claude o Copilot son **modelos de lenguaje**: predicen texto (y ahora también leen imágenes, planillas y documentos) a partir de lo que aprendieron. No "saben" en el sentido humano y **no son responsables legalmente de nada**.

### Qué hace bien hoy
| Tarea | Ejemplo en una empresa uruguaya |
|---|---|
| Redactar y resumir | Mails, presupuestos, actas, respuestas a reclamos |
| Atención de primer nivel | Contestar preguntas frecuentes por WhatsApp o web, 24 horas |
| Ordenar información | Resumir un contrato largo, sacar datos de facturas o planillas |
| Traducir | Documentos para clientes del exterior |
| Programar | Planillas con fórmulas, macros, pequeños sistemas internos |
| Analizar datos | Ventas por mes, gastos, comparar proveedores |
| Primer borrador | Publicaciones de redes, descripciones de productos, manuales |

### Qué NO hace (o hace mal)
| Límite | Por qué importa |
|---|---|
| **Inventa con seguridad** ("alucina") | Puede dar una cifra, una ley o un artículo que no existe. Todo lo importante hay que revisarlo |
| No conoce la empresa | Si no se le conectan los datos propios, responde en general |
| No firma ni responde | Una respuesta errónea a un cliente o a la DGI es responsabilidad de la empresa |
| Trabajo físico | No repara, no carga, no atiende un mostrador (eso es robótica) |
| Criterio y trato | Negociar, contener a un cliente enojado o decidir con información incompleta sigue siendo humano |
| Datos personales | Usarla con datos de clientes o empleados tiene reglas (Ley 18.331 y resolución 24/2026, ver sección 9) |

**Lo que dicen los estudios** [HECHO, estudios internacionales]:
- En un centro de atención al cliente de EE.UU., la IA subió la productividad **14% en promedio** y **34% en los empleados nuevos**; casi nada en los más expertos (Brynjolfsson, Li y Raymond).
- En tareas de redacción profesional, el tiempo bajó **≈ 40%** (Noy y Zhang, *Science*, 2023).
- **Ojo:** son tareas puntuales, no la jornada entera. Nadie ahorra 40% de su día.

### Las cinco etapas de uso en una empresa
Es una clasificación nuestra para ordenar el informe, **no un indicador oficial**.

| Etapa | Qué es | Dónde está Uruguay |
|---|---|---|
| 1. Consulta | Redactar, traducir, preguntar | **Uso extendido**, casi siempre con cuentas personales |
| 2. Asistente con datos propios | La IA accede a documentos y sistemas de la empresa | En expansión, sobre todo en grandes empresas |
| 3. Automatización de procesos | Facturación, clasificación de documentos, atención comercial | Casos concretos |
| 4. Agentes | Ejecutan tareas por su cuenta y reportan (ej.: pagos con agentes de Santander y Visa) | Pruebas piloto |
| 5. Empresa coordinada por agentes | Agentes de varias áreas trabajan juntos bajo supervisión humana | Escenario futuro |

**No existe un relevamiento** de cuántas empresas uruguayas están en cada etapa. Estar en la etapa 1 o en la 4 cuenta igual como "empresa que usa IA" en las estadísticas.

---

## 2. Cuánto se usa en Uruguay

### Cuadro 1 — Empresas que usan IA (estimación 2025) [ESTUDIO, CEPAL-CENIA, ILIA 2026, presentado el 20/10/2026]
| | Uruguay | Chile | Brasil | Promedio región |
|---|---|---|---|---|
| **Todas las empresas** | **16,5%** (1.º de la región) | 13,5% | 13,0% | 9,1% |
| **Grandes** | **49,8%** | 42,1% | 41,4% | 27,6% |
| **Pequeñas** | 12,2% | 10,3% | 10,1% | 6,8% |

- Son **estimaciones econométricas**, no una encuesta a empresas uruguayas.
- ChatGPT trajo un promedio de la OCDE de **52%** para las grandes empresas [SIN VERIFICAR]. Si es correcto, las grandes empresas uruguayas estarían cerca de los países desarrollados.

### Cuadro 2 — Uso de las personas [ENCUESTA, CEPE-UTDT y Fundar, ago–set 2025, panel online]
| Indicador | Dato |
|---|---|
| Usa IA para fines personales | **41,8%** (otro 23% lo está considerando) |
| Usa **ChatGPT** | **76,1%** de los usuarios (Gemini 45,9%) |
| Paga una suscripción | **2,4%** |
| Usa IA en el trabajo | **20,6%** |
| En el trabajo, usa versión paga | **3,7%** |
| Su organización no tiene estrategia de IA | **59,3%** |
| Recibió capacitación | **19,8%** |
| Apoya que se regule | 58,4% |

- **Brechas:** la usa el 52,8% de los ingresos altos y el **23,1%** de los bajos; el 54,5% de la generación Z y el 32% de los mayores.
- **Límite de la encuesta:** excluye a quien no tiene internet y el propio informe da dos tamaños de muestra distintos (500 y 1.589).

### Cuadro 3 — Uso en el trabajo [ENCUESTA, Udelar-FCS, 702 ocupados, dic-2025, telefónica]
| Indicador | Dato |
|---|---|
| Usó IA generativa en el trabajo alguna vez | **34%** |
| La usa seguido (diario o semanal) | **20%** |
| Empezó por iniciativa propia | **66%** |
| Se la exigió el empleador | 13% |
| Dice que el trabajo se aceleró (entre usuarios) | 67% |
| Más exigencias sin más sueldo | 38% |
| Se siente vigilado por sistemas que no entiende | 30% |
| Cree que su empleo puede estar en riesgo | 22% |

**Uso frecuente por sector:** finanzas y servicios profesionales **51%**; enseñanza y comunicación-transporte 36%; salud, administración pública y agro ≈ 14%; comercio **11%**; servicio doméstico 2%.

### Cuadro 4 — Qué dicen los dueños y gerentes [ENCUESTA, PwC, encuesta global a CEO, ene-2026]
| | Uruguay | Mundo |
|---|---|---|
| Ganó ingresos extra con IA | **6%** | 30% |
| Bajó costos con IA | **19%** | 26% |
| Uso intensivo en demanda, soporte o productos | 5% | — |
| Cree tener la tecnología lista para integrarla | 64% | — |

**Otros datos de uso:**
- Según OpenAI, entre el primer y el segundo trimestre de 2026 Uruguay estuvo entre los países que **más subieron** en uso de ChatGPT por habitante [HECHO].
- Según datos de Anthropic citados por CERES, Uruguay está **33.º en el mundo** en uso de Claude por habitante y 1.º en América Latina. La mitad de las conversaciones son de trabajo [PRENSA].

**Lectura:** el empleado ya la usa por su cuenta; la empresa todavía no la organizó. Eso es lo que miden los casos X e Y.

---

## 3. Aplicaciones que ya existen en Uruguay

| Sector | Qué se hace | Situación | Etiqueta |
|---|---|---|---|
| Banca | **Santander y Visa** completaron compras reales hechas por agentes de IA en 5 países, incluido Uruguay (compraron libros) | Piloto, mar-2026 | HECHO |
| Telecomunicaciones | **Antel**: centro de datos de IA en Pando (US\$ 8 M) y nuevo data center en Las Piedras (US\$ 70 M, obras desde jul-2027, operación en 2029) | Anunciado | HECHO |
| Sector público | **AI for Good Lab** de Microsoft y el LATU, para proyectos de interés público | En marcha desde mar-2026 | HECHO |
| Recursos humanos | Plataformas que revisan currículums y hacen entrevistas iniciales (ChatGPT nombra a "PIA") | Comercial | SIN VERIFICAR |
| Atención al cliente | Asistentes de WhatsApp conectados a agendas y sistemas (ChatGPT nombra a "Roma AI"; también existe DavinciBot) | Comercial | SIN VERIFICAR |
| Frigoríficos | Lectura de etiquetas y control de inventario | Comercial | SIN VERIFICAR |
| Agro | UTEC: detección temprana de plagas con drones e IA | Desarrollo | SIN VERIFICAR |

---

## 4. Qué hizo el Estado

| Qué | Dato | Etiqueta |
|---|---|---|
| Base legal | Artículo 74 de la Ley 20.212 (2023): encargó a Agesic la estrategia de IA y recomendaciones para regularla | HECHO |
| Recomendaciones de regulación | Agesic las entregó al Parlamento el 28/6/2024 | HECHO |
| Estrategia Nacional de IA 2024–2030 | Aprobada el 21/11/2024 | HECHO |
| "Espacios controlados de prueba" | Decreto 276/025 (2/12/2025): proyectos con datos e IA, con autorización caso a caso | HECHO |
| **Resolución 24/2026 de la URCDP** | Transparencia en decisiones automatizadas (ver sección 9) | HECHO |
| Ley de IA | Según el columnista Fernando Brum, en marzo de 2026 el gobierno dijo que no planea enviar una ley al Parlamento | OPINIÓN, falta fuente oficial |
| Presupuesto propio de la estrategia | La misma columna afirma que no tiene línea presupuestal | OPINIÓN, sin verificar |
| Ranking de IA responsable (GIRAI 2026) | Uruguay puesto 22 del mundo y 3.º de América del Sur y Central | HECHO |
| Índice Latinoamericano de IA (ILIA 2026) | Uruguay 3.º (67,0 puntos), detrás de Chile y Brasil; 1.º en adopción empresarial | HECHO |

**Lo que falta saber:** cuántos organismos públicos usan IA, con qué cuentas, con qué reglas y cuánto pagan.

---

## 5. El empleo: quién queda expuesto

### Cuadro 5 — Exposición de las ocupaciones a la IA [ESTUDIO, CERES, presentado el 1/12/2026]
Analiza **1.518.442 trabajadores** (≈ 90% del empleo con datos disponibles). Datos preliminares de McKinsey.

| Grupo | Trabajadores | Qué significa |
|---|---|---|
| **Exposición media o alta** | **≈ 604.000** (39,8%) | Buena parte de sus tareas puede hacerla o asistirla una IA |
| …donde predomina la **colaboración** | ≈ 406.000 | La IA ayuda al trabajador; no lo reemplaza |
| …donde predomina la **sustitución** | ≈ 125.000 | La IA puede hacer el trabajo |
| **Exposición baja** | **≈ 915.000** (60,2%) | Operarios, peones y tareas manuales (96% de ellos en exposición baja) |

**Por tipo de ocupación:**
| Ocupación | Total | Dato de exposición |
|---|---|---|
| Directores, gerentes y profesionales | ≈ 305.000 | ≈ 174.000 con exposición media o alta, **colaborativa** |
| Técnicos de nivel medio | ≈ 141.000 | ≈ 31.000 con potencial colaborativo |
| **Apoyo administrativo** | ≈ 176.000 | **≈ 90.000 en exposición alta, sobre todo sustitutiva** |
| Servicios y ventas | ≈ 383.000 | ≈ 142.000 con potencial colaborativo |
| Operarios y ocupaciones elementales | ≈ 528.000 | 96% en exposición baja |

**Cómo leerlo:**
- "Expuesto" **no es** "despedido". Significa que sus tareas pueden cambiar mucho.
- Lo mismo concluyó el **FMI** en 2025: en Uruguay, gerentes y profesionales tienen alta exposición pero se **complementan** con la IA; los **administrativos** son los más expuestos a la **sustitución** [HECHO].
- **Visión regional:** la OIT y el Banco Mundial estiman que entre el 26% y el 38% de los empleos de América Latina están expuestos, pero solo del **2% al 5%** podría automatizarse por completo [HECHO].
- **Educación:** ≈ 182.000 trabajadores sin bachillerato completo están en exposición media o alta (CERES). Son los que más dificultad tendrán para reconvertirse.

---

## 6. Ventajas y desventajas para una empresa

### Ventajas
| Ventaja | Detalle | Etiqueta |
|---|---|---|
| **Barata frente al sueldo** | Una licencia empresarial cuesta US\$ 20–25 por mes; una hora de un administrativo cuesta ≈ \$U 480 (US\$ 12) | HECHO + CÁLCULO |
| **Rápida de probar** | No requiere comprar equipos ni contratar programadores | HECHO |
| **Más útil para los nuevos** | Los menos experimentados son los que más mejoran | HECHO, estudio |
| **Atención fuera de hora** | Primera respuesta automática por WhatsApp | HIPÓTESIS |
| **Pymes que compiten** | Tareas que antes requerían un especialista (traducción, diseño, análisis) quedan al alcance | HIPÓTESIS |
| **Ahorros que no son de personal** | En la industria puede anticipar fallas de máquinas; en seguridad, filtrar falsas alarmas entre miles de cámaras | HIPÓTESIS |

### Desventajas y riesgos
| Desventaja | Detalle | Etiqueta |
|---|---|---|
| **Errores con apariencia de verdad** | Una cifra inventada en un presupuesto o un artículo de ley falso cuesta plata y reputación | HECHO |
| **"IA en negro"** | Con el 96% usando cuentas gratis en el trabajo, los datos de clientes pueden salir de la empresa sin control | CÁLCULO + HIPÓTESIS |
| **Obligaciones legales nuevas** | Si un sistema puntúa a personas (empleados, clientes, crédito), hay que explicar cómo y evaluar el impacto (resolución 24/2026) | HECHO |
| **Costo en dólares** | La licencia sube o baja con el proveedor y el tipo de cambio | HECHO |
| **Dependencia de un proveedor extranjero** | Cambiar de herramienta implica recapacitar y rehacer procesos | HIPÓTESIS |
| **El ahorro no es automático** | Sin cambiar procesos, el tiempo liberado se diluye | HIPÓTESIS |
| **Clima laboral** | El 38% ya siente más exigencias sin más sueldo; el 22% teme por su empleo | ENCUESTA |
| **Curva de aprendizaje** | Solo 1 de cada 5 recibió capacitación | ENCUESTA |

---

## 7. Caso X: una pyme de oficina

### Los supuestos [SUPUESTO — cambialos por los tuyos]
- Empresa de servicios con **20 empleados de oficina** (administración, atención al cliente, ventas).
- Sueldo nominal: **\$U 60.000 por mes** cada uno.
- Jornada de 44 horas semanales, 44 semanas efectivas al año (≈ 1.936 horas).
- Plan empresarial a **US\$ 20 por usuario por mes** (pago anual) [HECHO, precio de OpenAI; el plan mensual sale US\$ 25].
- Capacitación: **8 horas** por empleado, una sola vez.

### Lo que cuesta un empleado [CÁLCULO]
| Concepto | Cálculo | Resultado |
|---|---|---|
| Sueldos en el año | 12 sueldos + aguinaldo + salario vacacional ≈ 13,67 | ≈ \$U 820.000 |
| Aportes patronales | 12,625% (jubilatorio 7,5% + FONASA 5% + FRL) | ≈ \$U 104.000 |
| **Costo anual por empleado** | | **≈ \$U 924.000 (≈ US\$ 23.000; ≈ US\$ 1.925 por mes)** |
| **Costo por hora trabajada** | 924.000 ÷ 1.936 h | **≈ \$U 477 (≈ US\$ 12)** |

No incluye el seguro del BSE ni otros costos (local, equipos): el costo real es algo mayor.

### Lo que cuesta la IA [CÁLCULO]
| Concepto | Monto |
|---|---|
| 20 licencias × US\$ 20 × 12 meses | US\$ 4.800 ≈ **\$U 192.000 al año** |
| Capacitación (160 horas de trabajo) | ≈ **\$U 76.000** (solo el primer año) |
| **Total primer año** | **≈ \$U 268.000** |

### Tres escenarios [CÁLCULO]
| Escenario | Horas ahorradas por persona por semana | Valor del tiempo liberado (año) | Neto 1.er año | Neto desde el 2.º año | Equivale a… |
|---|---|---|---|---|---|
| **Flojo** | 1 h (2% de la jornada) | \$U 420.000 | **\$U 152.000** | \$U 228.000 | 0,45 puestos |
| **Medio** | 2,5 h (6%) | \$U 1.050.000 | **\$U 781.000** | \$U 858.000 | 1,1 puestos |
| **Bueno** | 5 h (11%) | \$U 2.099.000 | **\$U 1.831.000** | \$U 1.907.000 | 2,3 puestos |

**Por qué 1 a 5 horas y no más:** los estudios muestran ahorros grandes **en ciertas tareas**, no en toda la jornada. Un administrativo pasa parte del día en llamadas, reuniones, mostrador o esperando a otros.

**Caso X en una frase:** en el escenario medio, **las licencias cuestan lo que un quinto del costo anual de un empleado y libera el tiempo de un empleado entero**. Pero ese ahorro solo existe si la empresa decide qué hace con ese tiempo.

---

## 8. Caso Y: una gran empresa

Para una gran empresa, la cuenta no es de licencias sueltas: implica conectar la IA al ERP, la contabilidad, el CRM y el inventario, con permisos, controles y auditoría.

### Los supuestos [SUPUESTO]
- **500 empleados**, con un costo laboral de **US\$ 1.925 por mes** cada uno (el del caso X).
- Presupuesto de IA: **US\$ 20.000 por mes** (licencias, integración y nube).
- La IA permite necesitar entre un **5% y un 10% menos de puestos**, por no reposición de vacantes.

### Resultado [CÁLCULO]
| | Reducción del 5% | Reducción del 10% |
|---|---|---|
| Puestos que no se reponen | 25 | 50 |
| Costo laboral evitado por mes | US\$ 48.000 | US\$ 96.000 |
| Menos el gasto en IA | −US\$ 20.000 | −US\$ 20.000 |
| **Ahorro neto por mes** | **US\$ 28.000** | **US\$ 76.000** |
| **Ahorro neto por año** | **≈ US\$ 340.000** | **≈ US\$ 915.000** |

- **Es una simulación, no un pronóstico.** No incluye la inversión inicial ni el costo de los errores.
- ChatGPT hizo la misma cuenta con US\$ 1.500 por empleado y le dio US\$ 660.000 al año para el 10%. La diferencia está en el costo laboral supuesto.
- **Si en vez de no reponer se despide,** hay que sumar las indemnizaciones (un sueldo por año trabajado, con tope de seis) [HECHO, legislación laboral].
- **La presión competitiva:** si una empresa produce lo mismo más barato, sus competidores tendrán incentivos para hacer lo mismo [HIPÓTESIS].

### Dónde podrían aplicarla las grandes empresas uruguayas [HIPÓTESIS]
**Son usos posibles. No significa que estas empresas ya los tengan.**

| Sector | Usos posibles |
|---|---|
| Supermercados | Reposición automática, predicción de ventas, menos desperdicio |
| Bancos | Atención, análisis de documentos, detección de fraude |
| Celulosa y forestación | Mantenimiento predictivo, logística |
| Frigoríficos | Control de calidad, trazabilidad, consumo de energía |
| Seguridad privada | Análisis de video, filtrado de falsas alarmas |
| Telecomunicaciones | Soporte técnico, detección de fallas en la red |
| Transporte | Recorridos, frecuencias y mantenimiento de flota |
| Energía y agua (UTE, ANCAP, OSE) | Predicción de demanda, detección de fugas y anomalías |

---

## 9. Datos personales: la regla nueva

La **resolución 24/026 de la URCDP, "Sobre transparencia y responsabilidad proactiva"** (firmada el 11/9/2026, publicada el 18/11/2026), aclara cómo se aplica la Ley 18.331 a la IA. Se basa en los artículos 13 literal G, 16 y 34 literal i de esa ley [HECHO, texto oficial en gub.uy/urcdp]:

- **Quién:** todos los responsables y encargados de datos alcanzados por la ley uruguaya (artículo 3 de la Ley 18.331 y artículo 37 de la Ley 19.670), lo que puede incluir a empresas del exterior.
- **Cuándo aplica lo principal:** cuando un sistema automático **evalúa a personas**: rendimiento laboral, crédito, confiabilidad o conducta, entre otros.
- **Qué tiene que explicar, como mínimo:**
  - qué datos usa, de dónde salen, cuánto pesa cada uno y cómo segmenta;
  - qué hace el sistema;
  - cómo se llama el programa, para qué sirve y qué funciones tiene.
  Debe figurar en la política de privacidad, en lenguaje claro, y darse a quien lo pida.
- **Evaluación de impacto:** obligatoria al adoptar IA para tratar datos personales, con privacidad desde el diseño.
- **Personas en el proceso:** tiene que haber intervención humana para explicar y revisar lo que hace el sistema y atender reclamos.
- **Lo que está en internet no es "fuente pública" por estar en internet:** la lista de fuentes públicas de la ley es cerrada.
- **Inferencias:** lo que el sistema deduce de una persona también es un dato personal protegido.
- **Menores:** protección especial, evaluación de impacto específica y prohibición de perfilarlos sin causa justificada.
- **Plazo:** **seis meses desde la publicación** para actualizar las políticas de privacidad y hacer la evaluación de impacto. Contando desde el 18/11/2026, vence el **18/5/2027** [CÁLCULO; la resolución no da la fecha].
- **Control:** la URCDP tiene que diseñar un plan de fiscalización.

**Resolución hermana, la 23/026** (misma fecha): recomienda a quien publica datos personales en su web tomar medidas para que buscadores, chatbots y agentes de IA no los recojan, por ejemplo con robots.txt o acceso con usuario [HECHO].

**Para una empresa:** usar IA para ordenar currículums, evaluar empleados o decidir créditos sin explicar cómo funciona ya no es solo un riesgo de reputación: es un incumplimiento.

---

## 10. El Estado: los 38.000 puestos de CERES

**Lo que propone CERES** [ESTUDIO + PRENSA]:
- ≈ **38.000** funcionarios están en ocupaciones de alta exposición donde predomina la **sustitución**. Son el **15%** del sector público, contra el **7%** en el privado.
- ≈ **13.000** funcionarios se jubilan o renuncian cada año.
- La propuesta: **no reponer** esos puestos durante unos tres años y reasignar tareas, **sin despidos**.

**Cuánto sería** [CÁLCULO, de la prensa, no de CERES]:
- Un medio calculó ≈ **US\$ 900 M al año** con un sueldo de US\$ 2.000 por mes (38.000 × 2.000 × 12 = US\$ 912 M, sin cargas).
- El director de CERES lo calificó de "impactante", pero **no es una cifra del estudio**.

**Lo que falta para saber si es real:**
- Cuántos de esos 38.000 están en organismos que **pueden** dejar de reponer (no es lo mismo un administrativo de un ministerio que uno de un hospital).
- Cuánto cuesta la tecnología que los reemplazaría.
- Qué organismos ya usan IA y con qué resultados: BPS, DGI, OSE, UTE, Antel, ANCAP, intendencias y ministerios. **Son candidatos para pedidos de acceso a la información.**

---

## 11. El problema que pocos miran: el BPS

Si la IA permite producir lo mismo con menos empleados, **baja la base sobre la que se cobran los aportes**.

**Una cuenta para dimensionarlo** [CÁLCULO + SUPUESTO]:
- Un administrativo con sueldo de \$U 60.000 genera ≈ **US\$ 6.600 al año** en aportes al BPS (patronales y personales: jubilación, FONASA y FRL).
- Si **1 de cada 10** de los 90.000 administrativos más expuestos no se repusiera (9.000 puestos), el sistema dejaría de recibir ≈ **US\$ 60 M al año**.
- Como referencia, eso es menos del 1% de lo que recauda el BPS por aportes (ver el caso 7, "El BPS, en números").

**Por qué no es una consecuencia segura** [HIPÓTESIS]:
- La mayor productividad puede generar nuevas actividades, mejores sueldos y más inversión, que también aportan.
- Las preguntas abiertas son **quién se queda con el beneficio** de la automatización y **cómo se financia la seguridad social** en una población que envejece.
- **Nadie publicó** una estimación para Uruguay.

---

## 12. Soberanía tecnológica

- **Casi toda la IA que se usa en Uruguay se procesa en servidores del exterior** [HIPÓTESIS razonable: los proveedores principales son de EE.UU.].
- **Riesgos:** precios en dólares que decide el proveedor, cortes de servicio, confidencialidad y control de datos estratégicos.
- **Lo que hay en el país:** el centro de datos de IA de Antel en Pando, el futuro data center de Las Piedras y el acuerdo de Antel con Google Cloud para alojar infraestructura en Uruguay [HECHO].
- **La alternativa:** modelos abiertos que se pueden instalar localmente. Sirven para datos sensibles, pero exigen equipos y personal que los mantenga [HIPÓTESIS].

---

## 13. Qué debería hacer cada uno

**Una empresa que quiera empezar:**
1. Medir antes: cuántas horas se van en mails, presupuestos, reclamos y planillas.
2. Pagar cuentas empresariales y prohibir pegar datos de clientes en cuentas gratuitas.
3. Empezar por 2 o 3 tareas, no "por toda la empresa".
4. Fijar reglas: qué se revisa siempre (montos, normas, datos personales).
5. Si un sistema evalúa a personas, cumplir la resolución 24/026 antes del 18 de mayo de 2027.
6. Decidir de antemano qué se hace con el tiempo liberado, y medir después.

**El Estado:**
1. Publicar cuántos organismos usan IA, con qué cuentas, con qué reglas y cuánto pagan.
2. Dar a la estrategia 2024–2030 un presupuesto y metas medibles.
3. Responder con datos la propuesta de CERES: cuántas vacantes se pueden no reponer, y dónde.
4. Medir el efecto en el empleo y en la recaudación del BPS.

---

## 14. Conclusión

**Lo que dicen los números, sin color político:**
- **Uruguay lidera la región en uso de IA**, en personas y en empresas, pero casi siempre con herramientas gratuitas y sin reglas.
- **Para una empresa de oficina, las cuentas cierran con poco:** con 2,5 horas ahorradas por semana por persona, el tiempo liberado vale unas 4 veces lo que se paga.
- **El empleo más expuesto es el administrativo:** ≈ 90.000 en el sector privado y público, y ≈ 38.000 funcionarios según CERES.
- **El ahorro es potencial, no automático:** casi ningún empresario uruguayo dice haberlo visto en sus ingresos.

**Los argumentos de quienes empujan la adopción:**
- Es una herramienta barata frente a un costo laboral de los más altos de la región.
- Mejora más a los empleados nuevos y libera tiempo para tareas de más valor.
- En el Estado, no reponer vacantes permitiría ahorrar sin despedir a nadie.

**Los argumentos de quienes piden ir con cuidado:**
- Los errores de la IA son difíciles de detectar y la responsabilidad es de quien la usa.
- Ya hay trabajadores con más exigencias sin más sueldo, y menos aportes pueden afectar al BPS.
- Los datos salen del país y la regulación todavía es parcial.

**La verdad de la milanesa:** la IA no es magia ni amenaza: es una herramienta barata que **ahorra tiempo en tareas concretas**. Si una empresa o el Estado la pagan, la ordenan y deciden qué hacer con las horas que libera, los números dan. Si se deja librada a que cada uno la use como pueda, lo único seguro es el riesgo.

---

## PENDIENTES
1. Confirmar el promedio de la OCDE (52%) de adopción en grandes empresas (dato de ChatGPT).
2. Confirmar PIA, Roma AI, los casos de frigoríficos y el proyecto de drones de UTEC (datos de ChatGPT).
3. Confirmar con una fuente oficial si el gobierno descartó enviar una ley de IA.
4. Leer el documento completo de CERES ("Levantar la mirada: nuevas fronteras para volver a crecer") y ver cómo se reparten los 38.000 puestos por organismo.
5. Cuánto paga el Estado en licencias de IA (pedido de acceso o compras estatales).
6. Si los servicios de IA contratados desde el exterior pagan IVA en Uruguay.
7. Una estimación seria del efecto en los aportes al BPS.
8. El estudio de CERES y McKinsey sobre Uruguay previsto para el primer semestre de 2027.

---

## ANEXO — Idea para el video de YouTube (propuesta de ChatGPT)
**Título:** Uruguay frente a la inteligencia artificial: ¿estamos preparados? · 25 a 35 minutos

| Capítulo | Contenido |
|---|---|
| I. La revolución silenciosa | De preguntarle a la IA a que haga cosas sola (agentes) |
| II. Uruguay hoy | Los números de uso: personas, empresas, Estado |
| III. La empresa del futuro | Casos X e Y |
| IV. El empleo expuesto | Los 604.000, los 90.000 administrativos |
| V. El Estado | Los 38.000 puestos de CERES |
| VI. ¿Quién financia al BPS? | Aportes, envejecimiento y productividad |
| VII. Soberanía tecnológica | Datos, data centers y dependencia |
| VIII. Uruguay 2035 | Escenarios |

---

## Fuentes
**Adopción en empresas y personas**
- CEPAL y CENIA, Índice Latinoamericano de IA (ILIA) 2026, vía El Jaya (22/10/2026): https://www.eljaya.com/274506/adopcion-ia-empresas-america-latina-ilia-2026/
- CEPAL, Adopción de la IA en empresas de América Latina (Jung, Katz y Valencia, 27/11/2026): https://www.cepal.org/en/node/91781
- CEPE (UTDT) y Fundar, Encuesta Nacional sobre Adopción de IA en Uruguay (set-2025): https://repositorio.utdt.edu/bitstreams/6ad6641e-9223-46d9-a14b-641e09e76632/download
- Acosta, M. J. (Udelar-FCS, 2026), Encuesta Nacional sobre Sistemas Digitales Avanzados y Trabajo: https://cienciassociales.edu.uy/wp-content/uploads/2026/05/Reporte_Encuesta_SDA_Trabajo_Acosta_VF.pdf
- El Observador, Encuesta de PwC a CEO (22/1/2026): https://www.elobservador.com.uy/ciencia-y-tecnologia/solo-el-6-los-ceos-uruguayos-reporta-ingresos-extra-ia-segun-una-encuesta-global-pwc-n6031911
- OpenAI, "De preguntar a hacer" (6/8/2026): https://openai.com/es-ES/index/how-the-world-is-putting-chatgpt-to-work/

**Empleo**
- CERES, vía Metropolitano (6/12/2026): https://metropolitano.uy/uruguay-lidera-en-america-latina-el-uso-de-inteligencia-artificial-pero-enfrenta-el-desafio-de-convertirla-en-productividad/
- CERES, 38.000 puestos públicos, vía La Red 21: https://www.lr21.com.uy/economia/1501188-ceres-ia-empleo-publico-38000-puestos-uruguay
- CERES y el cálculo de US\$ 900 M, vía Diario Cambio: https://www.diariocambio.com.uy/estudio-estima-que-la-ia-podria-sustituir-unos-38000-puestos-de-trabajo-en-el-estado-y-el-ahorro-de
- El Observador, McKinsey: US\$ 5.900 M (14/7/2026): https://www.elobservador.com.uy/uruguay-podria-sumar-us5900-millones-valor-economico-anual-mas-uso-ia-segun-mckinsey-n6050620
- OIT–Banco Mundial, La IA generativa y los empleos en América Latina y el Caribe: https://www.ilo.org/es/node/664436
- FMI, Uruguay Selected Issues 2025: https://www.imf.org/-/media/files/publications/selected-issues-papers/2025/english/sipea2025142.pdf.md
- El Observador, informe del FMI sobre exposición: https://www.elobservador.com.uy/ciencia-y-tecnologia/ia-y-trabajo-uruguay-quienes-estan-mas-expuestos-y-quienes-pueden-complementarse-segun-informe-del-fmi-n6026645
- Brynjolfsson, Li y Raymond, "Generative AI at Work" (NBER, 2023); Noy y Zhang, *Science* (2023)

**Aplicaciones**
- Santander, pagos con agentes de IA (12/3/2026): https://www.santander.com/es/sala-de-comunicacion/notas-de-prensa/2026/03/santander-y-visa-completan-en-latinoamerica-los-primeros-pagos-gestionados-integramente-por-agentes-de-ia
- Presidencia, Antel: data center de IA en Pando: https://www.gub.uy/presidencia/comunicacion/noticias/antel-implementara-2026-nuevo-centro-datos-inteligencia-artificial
- MIEM, Antel: data center en Las Piedras: https://www.gub.uy/ministerio-industria-energia-mineria/comunicacion/noticias/antel-construira-piedras-nuevo-data-center-inversion-us-70-millones
- MIEM, AI for Good Lab: https://www.gub.uy/ministerio-industria-energia-mineria/comunicacion/noticias/gobierno-microsoft-lanzan-laboratorio-ia-para-bien
- Ámbito, Antel y Google Cloud: https://www.ambito.com/uruguay/antel-ampliara-su-data-center-que-empresas-guarden-informacion-n6250063/amp

**Estado y regulación**
- Ley 20.212, artículo 74 (IMPO): https://impo.com.uy/bases/leyes/20212-2023/74
- Agesic, Estrategia Nacional de IA 2024–2030: https://www.gub.uy/agencia-gobierno-electronico-sociedad-informacion-conocimiento/comunicacion/publicaciones/estrategia-nacional-inteligencia-artificial-2024-2030
- Agesic, Recomendaciones para la regulación (28/6/2024): https://www.gub.uy/agencia-gobierno-electronico-sociedad-informacion-conocimiento/comunicacion/publicaciones/informe-sobre-recomendaciones-para-regulacion-inteligencia-artificial
- Decreto 276/025 (IMPO): https://impo.com.uy/bases/decretos/276-2025/1
- URCDP, Resolución N° 24/026 Sobre transparencia y responsabilidad proactiva (texto oficial): https://www.gub.uy/unidad-reguladora-control-datos-personales/institucional/normativa/resolucion-n-24026-sobre-transparencia-responsabilidad-proactiva
- URCDP, Resolución N° 23/026 (datos personales en sitios web y agentes de IA): https://www.gub.uy/unidad-reguladora-control-datos-personales/sites/unidad-reguladora-control-datos-personales/files/2026-11/resolucion%2023%2026%20%20urcdp.pdf
- Agesic, GIRAI 2026: https://www.gub.uy/agencia-gobierno-electronico-sociedad-informacion-conocimiento/comunicacion/noticias/uruguay-lidera-region-su-gobernanza-ia-responsable
- Fernando Brum, "El tiempo pasa, la IA no" (Montevideo Portal, 19/8/2026): https://www.montevideo.com.uy/Columnistas/Opinion--El-tiempo-pasa-la-IA-no--Escribe-Fernando-Brum-uc972388

**Precios y costo laboral**
- OpenAI, precios de ChatGPT Business: https://help.openai.com/es-es/articles/8792828-chatgpt-business-overview
- OpenAI, licencias Premium (10/8/2026): https://openai.com/es-ES/index/premium-seats-chatgpt-business/
- Aportes patronales 2026: https://hacecuentas.com/uy/calculadora-aporte-patronal-uruguay — **verificar con BPS antes de publicar**
