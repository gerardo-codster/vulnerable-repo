# Aikido MCP Agent Setup

Configuración del servidor MCP de Aikido para escaneo de seguridad con AI coding assistants.

## Prerequisitos

- Node.js 18+
- API Key de Aikido (obtener en https://app.aikido.dev → Settings → Integrations → API Keys)

## Configuración por IDE/Agent

### Kiro IDE

Archivo: `.kiro/settings/mcp.json` (ya incluido en la raíz del repo)

```json
{
  "mcpServers": {
    "aikido": {
      "command": "npx",
      "args": ["-y", "@aikidosec/mcp"],
      "env": {
        "AIKIDO_API_KEY": "<TU_API_KEY>"
      }
    }
  }
}
```

### VS Code / Cursor / Windsurf

Archivo: `.vscode/mcp.json`

```json
{
  "servers": {
    "aikido": {
      "command": "npx",
      "args": ["-y", "@aikidosec/mcp"],
      "env": {
        "AIKIDO_API_KEY": "<TU_API_KEY>"
      }
    }
  }
}
```

### Claude Code (CLI)

```bash
claude mcp add aikido -- npx -y @aikidosec/mcp
# Luego setear: export AIKIDO_API_KEY=<TU_API_KEY>
```

### OpenAI Codex CLI

Archivo: `~/.codex/config.json`

```json
{
  "mcpServers": {
    "aikido": {
      "command": "npx",
      "args": ["-y", "@aikidosec/mcp"],
      "env": {
        "AIKIDO_API_KEY": "<TU_API_KEY>"
      }
    }
  }
}
```

## Cómo funciona

1. El MCP server expone la herramienta `aikido_full_scan`
2. El AI assistant escanea automáticamente el código generado/modificado
3. Si encuentra vulnerabilidades, las reporta con remediación
4. El assistant aplica los fixes y re-escanea hasta que pase limpio

## Demo: Flujo de escaneo con Kiro

```
Tú: "Crea un endpoint que busque usuarios por nombre"
Kiro: [genera código] → [ejecuta aikido_full_scan] → [detecta SQLi] → [corrige a query parametrizada] → [re-escanea] → ✅ limpio
```
