# 🛡️ Aikido Security Demo — Vulnerable Repository

Repositorio de demostración con vulnerabilidades intencionales para mostrar las capacidades de [Aikido](https://aikido.dev) en detección, priorización y remediación de vulnerabilidades.

> ⚠️ **ADVERTENCIA**: Este código es intencionalmente vulnerable. NO usar en producción.

---

## 📁 Estructura del Repositorio

```
vulnerable-repo/
├── python-web-app/          # Flask app — SAST, DAST, Secrets
│   ├── app.py               # SQLi, XSS, Command Injection, Path Traversal
│   ├── requirements.txt     # Dependencias con CVEs conocidos
│   └── Dockerfile           # Container corriendo como root
├── python-api/              # FastAPI — SAST, SCA
│   ├── main.py              # SSRF, XXE, Unsafe YAML, Insecure JWT
│   ├── requirements.txt     # Dependencias vulnerables
│   └── Dockerfile           # Container corriendo como root
├── java-web-app/            # Spring Boot — SAST, SCA, Secrets, DAST
│   ├── pom.xml              # Log4Shell, Text4Shell, Jackson, Commons vulns
│   ├── src/main/java/       # SQLi, XSS, CMDi, SSRF, Path Traversal, Deserialization
│   ├── src/main/resources/  # H2 console expuesta, Actuator abierto, secrets
│   └── Dockerfile           # openjdk:11-jdk corriendo como root
├── docker-infra/            # IaC & Container misconfigs
│   ├── docker-compose.yml   # Privileged containers, secrets en env vars
│   └── terraform/main.tf    # S3 público, SG abierto, IAM admin, RDS sin encryption
├── mcp-agent/               # Configuración Aikido MCP para AI assistants
│   └── README.md            # Setup para Kiro, VS Code, Claude Code, Codex
├── .kiro/
│   ├── settings/mcp.json    # MCP server config para Kiro
│   └── steering/            # Steering files (product, aikido-scan, coding-standards)
└── .vscode/mcp.json         # MCP server config para VS Code/Cursor
```

---

## 🎯 Vulnerabilidades Incluidas

### SAST (Static Application Security Testing)
| Vulnerabilidad | Archivo | Línea | Severidad |
|---|---|---|---|
| SQL Injection | `python-web-app/app.py` | login(), get_user() | 🔴 Critical |
| Reflected XSS | `python-web-app/app.py` | search() | 🟠 High |
| Command Injection | `python-web-app/app.py` | ping() | 🔴 Critical |
| Path Traversal | `python-web-app/app.py` | read_file() | 🟠 High |
| Insecure Deserialization | `python-web-app/app.py` | load_object() | 🔴 Critical |
| SSRF | `python-api/main.py` | fetch_url() | 🟠 High |
| XXE | `python-api/main.py` | parse_xml() | 🟠 High |
| Unsafe YAML Load | `python-api/main.py` | parse_config() | 🟠 High |
| Insecure JWT (alg:none) | `python-api/main.py` | protected() | 🔴 Critical |
| Mass Assignment | `python-api/main.py` | update_user() | 🟡 Medium |
| SQL Injection | `java-web-app/.../VulnerableController.java` | getUser(), login() | 🔴 Critical |
| Reflected XSS | `java-web-app/.../VulnerableController.java` | search() | 🟠 High |
| Command Injection | `java-web-app/.../VulnerableController.java` | ping() | 🔴 Critical |
| Path Traversal | `java-web-app/.../VulnerableController.java` | readFile() | 🟠 High |
| SSRF | `java-web-app/.../VulnerableController.java` | fetchUrl() | 🟠 High |
| Insecure Deserialization | `java-web-app/.../VulnerableController.java` | deserialize() | 🔴 Critical |

### SCA (Software Composition Analysis)
| Dependencia | Versión | CVE | Severidad |
|---|---|---|---|
| pyjwt | 1.7.1 | CVE-2022-29217 | 🔴 Critical |
| jinja2 | 2.11.3 | CVE-2024-22195 | 🟡 Medium |
| cryptography | 3.3.2 | Múltiples | 🟠 High |
| pyyaml | 5.3.1 | CVE-2020-14343 | 🔴 Critical |
| requests | 2.25.0 | CVE-2023-32681 | 🟡 Medium |
| urllib3 | 1.26.5 | CVE-2023-43804 | 🟡 Medium |
| log4j-core | 2.14.1 | CVE-2021-44228 (Log4Shell) | 🔴 Critical |
| log4j | 1.2.17 | CVE-2021-4104 | 🟠 High |
| jackson-databind | 2.9.10.8 | CVE-2020-36518 | 🟠 High |
| commons-text | 1.9 | CVE-2022-42889 (Text4Shell) | 🔴 Critical |
| commons-collections | 3.2.1 | CVE-2015-6420 | 🔴 Critical |
| snakeyaml | 1.30 | CVE-2022-1471 | 🔴 Critical |

### Secrets Detection
| Secret | Archivo |
|---|---|
| AWS Access Key + Secret Key | `python-web-app/app.py` |
| Stripe Secret Key | `python-web-app/app.py` |
| Database Password | `python-web-app/app.py` |
| JWT Secret | `python-api/main.py` |
| API Key | `python-api/main.py` |
| Secrets en docker-compose env vars | `docker-infra/docker-compose.yml` |
| RDS Password en Terraform | `docker-infra/terraform/main.tf` |
| AWS Keys + Stripe + JWT + DB Password | `java-web-app/.../VulnerableController.java` |
| Secrets en application.properties | `java-web-app/.../application.properties` |

### IaC (Infrastructure as Code)
| Misconfiguration | Archivo | Severidad |
|---|---|---|
| S3 bucket público sin encryption | `terraform/main.tf` | 🔴 Critical |
| Security Group abierto 0.0.0.0/0 | `terraform/main.tf` | 🔴 Critical |
| RDS público sin encryption | `terraform/main.tf` | 🔴 Critical |
| IAM policy Action:* Resource:* | `terraform/main.tf` | 🔴 Critical |
| Containers privilegiados | `docker-compose.yml` | 🟠 High |
| Docker socket montado | `docker-compose.yml` | 🔴 Critical |

### DAST (Dynamic Application Security Testing)
| Hallazgo | Endpoint | Severidad |
|---|---|---|
| Admin endpoint sin autenticación | `/admin/users` | 🔴 Critical |
| Destructive endpoint sin auth | `/admin/delete` | 🔴 Critical |
| Environment variables expuestas | `/debug` | 🔴 Critical |
| Debug mode habilitado | Flask `debug=True` | 🟠 High |
| H2 Console expuesta sin auth | `/h2-console` (Java) | 🔴 Critical |
| Actuator endpoints abiertos | `/actuator/*` (Java) | 🟠 High |

---

## 🎬 Guía de Demo Paso a Paso

### Pre-requisitos
1. Cuenta de Aikido con acceso al dashboard
2. Repo conectado a Aikido (Bitbucket integration)
3. API Key de Aikido para MCP (Settings → Integrations → API Keys)
4. Node.js 18+ (para el MCP server)

### Paso 1: Conectar el Repo a Aikido (2 min)
1. En Aikido dashboard → **Code Scanning** → **Connect Repository**
2. Seleccionar Bitbucket → workspace `codstermxadmin` → repo `vulnerable-repo`
3. Aikido inicia el primer scan automáticamente

### Paso 2: Mostrar Resultados del Scan (5 min)
1. Abrir el dashboard de Aikido → ver el feed de findings
2. Mostrar cómo Aikido categoriza por tipo: SAST, SCA, Secrets, IaC
3. Mostrar la **priorización por severidad** y **reachability analysis**
4. Destacar: "No solo lista CVEs, analiza si la vulnerabilidad es realmente alcanzable en tu código"

### Paso 3: Deep Dive en un Finding SAST (3 min)
1. Click en el finding de SQL Injection en `python-web-app/app.py`
2. Mostrar: línea exacta, flujo de datos (user input → query), impacto, fix sugerido
3. Mostrar el diff del autofix propuesto (query parametrizada)

### Paso 4: Deep Dive en SCA (2 min)
1. Click en `pyjwt 1.7.1` → CVE-2022-29217
2. Mostrar: descripción del CVE, versión afectada, versión fix, si es reachable
3. Mostrar autofix: PR que actualiza `requirements.txt`

### Paso 5: Mostrar IaC Scanning (2 min)
1. Navegar a findings de IaC
2. Mostrar: S3 bucket público, SG abierto, IAM overpermissioned
3. Destacar: "Aikido escanea Terraform, CloudFormation, Docker, Kubernetes"

### Paso 6: Demo de AI + Aikido MCP (5 min)
1. Abrir el repo en Kiro IDE (o VS Code con Aikido plugin)
2. Verificar que el MCP server está activo (`.kiro/settings/mcp.json`)
3. Pedir al AI: *"Crea un endpoint que busque productos por nombre"*
4. Observar cómo el AI:
   - Genera el código
   - Ejecuta `aikido_full_scan` automáticamente
   - Detecta si hay SQLi u otra vuln
   - Corrige el código
   - Re-escanea hasta que pase limpio
5. Destacar: "El desarrollador no tiene que hacer nada extra, la seguridad está integrada en su flujo"

### Paso 7: Vista de Management (3 min)
1. Volver al dashboard de Aikido
2. Mostrar: vista por equipo/repo, tendencia de findings, SLA tracking
3. Mostrar: reportes de compliance (SOC2, ISO 27001)
4. Destacar: "Dirección tiene visibilidad completa sin depender de que el dev reporte"

### Paso 8: Remediación y Cierre (3 min)
1. Aceptar un autofix PR generado por Aikido
2. Mostrar cómo el finding desaparece tras el merge
3. Mostrar la mejora en el security score del repo
4. Cerrar con el ciclo: **Detección → Priorización → Remediación → Verificación**

---

## 💬 Talking Points

- **Reducción de ruido**: Aikido filtra falsos positivos con reachability analysis, no solo matchea patrones
- **Time-to-fix**: Con autofix, el ciclo detección→remediación pasa de días a minutos
- **Cobertura completa**: SAST + SCA + DAST + Secrets + IaC + Container scanning en una plataforma
- **Zero friction**: Se integra con GitHub/GitLab/Bitbucket, CI/CD existente, sin cambiar el workflow
- **AI-native**: MCP server que conecta con Kiro, Claude, Codex, Cursor, Windsurf
- **Compliance-ready**: Reportes para SOC2, ISO 27001, HIPAA listos para auditoría

---

## 🔧 Setup Local (Opcional)

```bash
# Levantar los servicios para demo DAST
cd docker-infra
docker-compose up -d

# Web app (Python) disponible en http://localhost:5000
# API (Python) disponible en http://localhost:8000/docs

# Java app (requiere Maven)
cd java-web-app
mvn spring-boot:run
# Disponible en http://localhost:8080
# H2 Console en http://localhost:8080/h2-console
# Actuator en http://localhost:8080/actuator
```

---

## 📚 Referencias

- [Aikido Documentation](https://help.aikido.dev)
- [Aikido MCP Plugin](https://help.aikido.dev/ai-and-dev-tools/aikido-mcp)
- [Aikido Bitbucket PR Gating](https://help.aikido.dev/pr-and-release-gating/bitbucket-pr-gating)
- [Aikido Reachability Analysis](https://help.aikido.dev/getting-started/reachability-analysis)
