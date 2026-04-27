# Product Context

## Overview
Repositorio de demostración de seguridad para Aikido (aikido.dev). Contiene múltiples subproyectos con vulnerabilidades intencionales para mostrar las capacidades de detección SAST, SCA, DAST, Secrets e IaC scanning.

## Subprojects
- **python-web-app**: Flask web app con vulnerabilidades SAST (SQLi, XSS, command injection, path traversal, insecure deserialization), DAST (endpoints sin auth, info leak) y secrets hardcoded.
- **python-api**: FastAPI API con SSRF, XXE, unsafe YAML, insecure JWT, mass assignment y dependencias vulnerables.
- **docker-infra**: Docker Compose con containers privilegiados y Terraform con IaC misconfigurations (S3 público, SG abierto, IAM overpermissioned).
- **java-web-app**: Spring Boot app con vulnerabilidades SAST (SQLi, XSS, CMDi, SSRF, path traversal, insecure deserialization), SCA (Log4Shell, Text4Shell, Jackson, Commons), secrets hardcoded, H2 console expuesta, Actuator abierto.
- **mcp-agent**: Configuración del MCP server de Aikido para AI coding assistants.

## Purpose
Este repo NO es para producción. Es un entorno controlado para demostrar cómo Aikido detecta, prioriza y remedia vulnerabilidades en el ciclo de desarrollo.

## Tech Stack
- Python 3.8+ (Flask, FastAPI)
- Java 11 (Spring Boot 2.5.x, Maven)
- Docker / Docker Compose
- Terraform (AWS)
- Aikido MCP (@aikidosec/mcp)
