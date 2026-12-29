# PI-1. Documentación y gestión del conocimiento
<!-- etiquetas: Docs as Code, Markdown, Mermaid, GitHub, GitBook, Trilium, Obsidian, Docker, Compose, WSL 2, Nginx Proxy Manager, ADR -->
<!-- repo: https://github.com/leinadesp/DOCUMENTACION-PI-ASIR -->

> **Estado:** terminada y ampliada el 10-12-2026, el 15-12-2026 (autenticación en dos pasos) y el 19-12-2026 (anexo: IA conectada al sistema de documentación, con y sin MCP). Como el proyecto final sobre el que documentar aún no está asignado, documento el propio despliegue de Trilium y Obsidian, que servirá de entorno reutilizable para el proyecto intermodular. La ampliación del enunciado pidió dos cosas más: desplegar Trilium en un servidor online (sauron) y publicar el repositorio como un GitBook.

## Objetivo
Documentar un proyecto técnico con la filosofía **Docs as Code** (documentación en Markdown dentro del repositorio y diagramas como código) y, a la vez, comparar y poner en marcha herramientas de gestión del conocimiento (PKM) que sirvan de cuaderno de bitácora: decisiones, errores y su solución, reparto de tareas y actas.

1. **Apartado A:** documentación técnica en la carpeta `docs/` de un repositorio público de GitHub, publicada además como un GitBook.
2. **Apartado B:** matriz de decisión entre herramientas PKM y despliegue de dos de ellas, con Trilium también en un servidor online.

El repositorio de esta práctica es independiente de este: [DOCUMENTACION-PI-ASIR](https://github.com/leinadesp/DOCUMENTACION-PI-ASIR). Aquí queda el resumen.

## Cómo funciona
```mermaid
flowchart TB
    subgraph PC["Portátil con Windows 11"]
        OB["Obsidian<br/>editor de la documentación"]
        VAULT["Repositorio clonado<br/>(bóveda de Obsidian)"]
        subgraph WSL["Docker Desktop sobre WSL 2"]
            TR["Trilium Notes :8080<br/>copia local"]
        end
    end
    GH["GitHub<br/>carpeta docs/ con Mermaid renderizado"]
    GB["GitBook<br/>sitio web de la documentación"]
    subgraph SV["Servidor sauron"]
        NPM["Nginx Proxy Manager<br/>HTTPS con Let's Encrypt"]
        TRS["Trilium Notes<br/>bitácora en línea"]
    end
    U["Navegador"]
    OB -->|"escribe Markdown"| VAULT
    VAULT -->|"plugin Git: commit y push"| GH
    GH -->|"Git Sync"| GB
    TR -.->|"trilium-data (scp)"| TRS
    U -->|"trilium.trixieando.es"| NPM
    NPM -->|"red Docker proxy"| TRS
```

Se usan para cosas distintas: **Obsidian** edita la documentación técnica que vive en el repositorio y **Trilium** guarda la bitácora (decisiones, errores, actas y operación). Lo que se escribe en Obsidian llega a GitHub en dos comandos y queda en el historial de Git; **GitBook** lee `docs/` de la rama `main` y lo publica como sitio web, así que la fuente de verdad sigue siendo Git. La bitácora viva de Trilium está en el servidor, tras Nginx Proxy Manager, y la copia del portátil queda como respaldo.

## Qué hice
**Apartado A: documentación en el repositorio**

1. Creé un repositorio público nuevo, con `README` y licencia **MIT**.
2. Consulté dos repositorios de referencia para ver cómo organizan `docs/`: un kit de Docs as Code con plantillas y un flujo de Actions, y el ejemplo oficial de GitHub basado en el método **Diátaxis**.
3. Redacté cuatro documentos en `docs/`: índice con tecnologías y versiones, arquitectura (con diagramas Mermaid de componentes y de secuencia), guía de despliegue desde cero y manual de usuario.
4. Dejé dos `README`: el de la raíz es la portada con los enlaces a la documentación y el de `docs/` es el índice de esa carpeta.
5. **Ampliación:** publiqué el repositorio con **GitBook** mediante Git Sync (dirección GitHub → GitBook), con tres ficheros: `gitbook-docs.yaml` (estructura del sitio), `docs/SUMMARY.md` (menú lateral) y `.gitbook.yaml`. Instalé la aplicación de GitBook solo sobre este repositorio.

**Apartado B: herramientas PKM**

1. Comparé cinco herramientas (Obsidian, Trilium, BookStack, Wiki.js y Confluence) en una matriz con tipo, alojamiento, colaboración, formatos, extensiones, privacidad, coste, licencia y despliegue.
2. Preparé el entorno: **WSL 2** y **Docker Desktop**.
3. Desplegué **Trilium** con Docker Compose en su propio directorio dentro de `stacks`.
4. Instalé **Obsidian**, abrí el repositorio clonado como bóveda y añadí el plugin **Git**.
5. Monté en Trilium la bitácora con cuatro bloques: gestión y planificación, arquitectura y diseño, operaciones e incidencias.
6. Registré cinco decisiones de arquitectura (ADR) y las incidencias.
7. **Ampliación:** desplegué Trilium en el servidor **sauron**: registro A del subdominio, datos del portátil copiados con `scp`, stack en `/stacks/trilium` en la red `proxy` sin publicar puertos, y un *Proxy Host* en Nginx Proxy Manager con certificado de Let's Encrypt. Probé la persistencia y una copia de seguridad con script.
8. **Ampliación:** activé la **autenticación en dos pasos (TOTP)** en el Trilium del servidor, con una aplicación de autenticación en el móvil y 8 códigos de recuperación guardados fuera del móvil (ADR-005).

## Comandos y configuración clave
```powershell
wsl --install                  # WSL 2 con Ubuntu; reiniciar si lo pide
wsl -l -v                      # la distribución debe usar la versión 2
docker --version
docker compose version

mkdir C:\stacks\trilium
cd C:\stacks\trilium
notepad docker-compose.yml     # crear el fichero con el Bloc de notas
docker compose up -d
docker ps                      # el contenedor debe salir Up y healthy
```

```yaml
services:
  trilium:
    image: triliumnext/trilium:latest
    container_name: trilium
    restart: unless-stopped
    ports:
      - "8080:8080"
    environment:
      TRILIUM_DATA_DIR: /home/node/trilium-data
    volumes:
      - ./trilium-data:/home/node/trilium-data
```

```powershell
git clone https://github.com/leinadesp/DOCUMENTACION-PI-ASIR.git
Set-Content .gitignore ".obsidian/"      # la configuración local de Obsidian no se sube
winget install --id Obsidian.Obsidian -e
```

| Pieza | Para qué sirve |
|---|---|
| `triliumnext/trilium` | Imagen de TriliumNext, la continuación mantenida del proyecto original, que está en modo de mantenimiento |
| `./trilium-data` | Volumen: los datos persisten al recrear el contenedor y basta copiar esta carpeta para hacer una copia de seguridad |
| `restart: unless-stopped` | El contenedor se levanta solo cuando arranca Docker Desktop |
| `.obsidian/` en `.gitignore` | Evita subir al repositorio la configuración local del editor |
| Plugin Git (Obsidian) | Añade las órdenes **Git: Commit all changes** y **Git: Push** en la paleta de comandos |

Para publicar un cambio desde Obsidian: escribir la nota, abrir la paleta (`Ctrl + P`), ejecutar **Git: Commit all changes** y después **Git: Push**.

### Trilium en el servidor (sauron)
```bash
# En el portátil: empaquetar los datos y enviarlos
tar -czf trilium-data.tar.gz -C C:\stacks\trilium trilium-data
scp trilium-data.tar.gz root@IP_DEL_SERVIDOR:~

# En el servidor: preparar el stack y descomprimir los datos
mkdir -p /stacks/trilium
tar -xzf ~/trilium-data.tar.gz -C /stacks/trilium
bash deploy-trilium.sh        # comprueba Docker y la red proxy, valida el compose y levanta
docker compose ps && docker compose logs --tail 20 trilium
```

```yaml
# /stacks/trilium/compose.yaml
services:
  trilium:
    image: triliumnext/trilium:latest
    container_name: trilium
    restart: unless-stopped
    environment:
      TRILIUM_DATA_DIR: /home/node/trilium-data
    volumes:
      - ./trilium-data:/home/node/trilium-data
    networks:
      - proxy                 # sin "ports:": solo se entra por Nginx Proxy Manager

networks:
  proxy:
    external: true
```

| Campo en Nginx Proxy Manager | Valor | Para qué sirve |
|---|---|---|
| Domain Names | `trilium.trixieando.es` | Nombre por el que se accede; el proxy lo usa para elegir el destino |
| Scheme | `http` | Trilium sirve sin cifrar dentro de la red `proxy`; el HTTPS lo pone el proxy |
| Forward Hostname / IP | `trilium` | Nombre del contenedor, que Docker resuelve en la red `proxy` |
| Forward Port | `8080` | Puerto interno; no está publicado en el servidor, así que no choca con otros |
| Block Common Exploits | Activado | Bloquea patrones de peticiones maliciosas habituales |
| Websockets Support | Activado | Necesario para que funcione la interfaz de Trilium |
| SSL | Let's Encrypt, Force SSL y HTTP/2 | Certificado válido y redirección de HTTP a HTTPS |

Antes hace falta un **registro A** `trilium` hacia la IP pública del servidor en el DNS del dominio; sin él, el navegador no encuentra el servidor y Let's Encrypt no puede validar el dominio. Los scripts de la práctica son `deploy-trilium.sh` (despliegue), `backup-trilium.sh` (para el servicio, crea un `.tar.gz` de `trilium-data` y lo arranca) y `restore-trilium.sh` (restaura una copia conservando la carpeta anterior).

### Autenticación en dos pasos (TOTP) en Trilium
Trilium se protege solo con una contraseña, y al estar publicado en Internet a quien la adivine o la filtre le bastaría para leer y modificar toda la bitácora. **TOTP** (contraseña de un solo uso basada en el tiempo) añade un segundo factor: el servidor y la aplicación del móvil comparten un secreto, que se transmite una sola vez con un código QR, y ambos calculan el mismo código de 6 dígitos a partir de ese secreto y de la hora, que cambia cada pocos segundos. Hacen falta así dos factores: algo que se sabe (la contraseña) y algo que se tiene (el móvil).

Requisitos:

- Trilium **0.107.0 o superior**, la primera versión que pide el segundo factor también en las aplicaciones de escritorio y móvil (el despliegue usa la 0.108.0).
- Una aplicación de autenticación compatible con TOTP (Google Authenticator, Microsoft Authenticator, Aegis…).
- En **Opciones → Contraseña y autenticación**, el método *Iniciar sesión con* debe ser **Contraseña local**.

Pasos:

1. **Opciones → Contraseña y autenticación**: la sección *Autenticación en dos factores* aparece como Inactiva; pulsar **Configurar**.
2. Escanear el código QR con la aplicación (o escribir el código manual) y teclear el código de 6 dígitos que genera. Hasta que no se confirma un código válido el TOTP no queda activado, así que no es posible bloquearse por error.
3. Guardar los **8 códigos de recuperación** (Copiar o Descargar) en un sitio seguro y fuera del móvil, por ejemplo un gestor de contraseñas. Cada uno vale una sola vez y no vuelven a mostrarse. Marcar la casilla de confirmación y pulsar **Finalizar configuración**.
4. Comprobar que el estado pasa a **Activa** y que quedan 8 de 8 códigos de recuperación.
5. Refrescar la página: el inicio de sesión pide ahora la contraseña y el código de un solo uso (o un código de recuperación).

| Situación | Qué pasa |
|---|---|
| Inicio de sesión | Contraseña y código de 6 dígitos de la aplicación; con *Recordarme* el navegador conserva la sesión |
| Se pierde el móvil | Se entra con la contraseña y un código de recuperación, en el mismo campo del código de un solo uso |
| Hay que cambiar los códigos | Desde las opciones se puede regenerar el juego (los anteriores dejan de valer) o quitar el 2FA y configurarlo de cero |
| Dispositivo nuevo | Una aplicación de escritorio o móvil que se conecta por primera vez debe presentar también el segundo factor; los ya configurados siguen sincronizando |

El QR y los códigos de recuperación son secretos del segundo factor, por eso no deben publicarse. Con esto, el acceso a la bitácora combina HTTPS con certificado válido, contraseña y segundo factor.

### Publicación con GitBook
```yaml
# gitbook-docs.yaml (raíz del repositorio)
$schema: https://api.gitbook.com/gitbook-docs.yaml
site:
  title: Documentación PI-1
  structure:
    - type: space
      key: docs
      title: Documentación
      default: true
      path: docs
      content:
        directory: ./docs
```

1. Crear el sitio en GitBook, indicando que el contenido ya está en un repositorio Git, y activar **Git Sync → GitHub**.
2. Instalar la aplicación de GitBook en GitHub con **Only select repositories**, solo sobre el repositorio de la práctica.
3. Elegir rama `main` y dirección **GitHub → GitBook**. Sin `gitbook-docs.yaml` en la raíz, el botón Sync queda desactivado.
4. Pulsar **Sync** e **Import and replace**: lo que se reemplaza es el contenido de GitBook (vacío), no el del repositorio. No usar *Swap direction*.
5. Para hacerlo público, **Publish** con visibilidad Public. Cada `push` a `main` actualiza el sitio.

### Matriz de decisión (resumen)
| Herramienta | Alojamiento | Colaboración | Coste y licencia | Ideal para |
|---|---|---|---|---|
| Obsidian | Local, archivos en el equipo | Sin tiempo real; por Git o con Sync de pago | Gratis; no es software abierto | Notas personales y chuletas |
| Trilium Notes | Autohospedado con Docker | Pensada para un usuario | Gratis, AGPL-3.0 | Base de conocimiento personal |
| BookStack | Autohospedado, necesita MySQL o MariaDB | Multiusuario con roles | Gratis, MIT | Wiki de equipo estructurada |
| Wiki.js | Autohospedado, necesita PostgreSQL | Multiusuario con grupos | Gratis, AGPL-3.0 | Wiki técnica sincronizada con Git |
| Confluence | Nube de Atlassian | Muy buena, en tiempo real | Gratis hasta 10 usuarios; después de pago | Empresa con Jira |

Los datos se contrastaron en las webs oficiales de cada herramienta el 22-11-2026, y pueden cambiar.

![GitBook publicado](img/gitbook-publicado.png "La documentación publicada en GitBook, a partir de los Markdown del repositorio.")

![Nota de Trilium con un diagrama](img/trilium-diagrama.png "La bitácora en Trilium, con el diagrama dentro de la nota.")

## Ampliación: IA al sistema de documentación (anexo)
**Enunciado de la ampliación:** indicar cómo unir Obsidian y Trilium con una IA, con o sin MCP. Todo lo que sigue se ejecutó en el entorno real (portátil con Windows 11, Claude Desktop, Node.js v22 y Trilium 0.108.0 en sauron) entre el 17 y el 18 de diciembre de 2026.

### Qué es MCP y qué vías hay
**MCP** (Model Context Protocol) es un protocolo abierto que permite a un asistente de IA usar herramientas externas: buscar, leer o escribir datos en otra aplicación. Un *servidor MCP* expone las herramientas y un *cliente MCP* las invoca cuando el usuario se lo pide; aquí el cliente es Claude Desktop y los servidores son programas que se ejecutan en el portátil con `npx`. Sin MCP, la IA solo trabaja con lo que se le da en la conversación; con MCP puede consultar y modificar la herramienta directamente, dentro de los permisos que se le configuren.

Las vías salen de cómo guarda cada herramienta la información: Obsidian guarda cada nota como un **archivo Markdown** en una carpeta (la bóveda) y Trilium las guarda en una **base de datos** que expone con su API **ETAPI**.

```mermaid
flowchart LR
    IA["Claude"]
    A1["Con MCP<br/>filesystem o plugin<br/>Local REST API"]
    A2["Sin MCP<br/>repositorio de GitHub<br/>o archivos adjuntos"]
    B1["Con MCP<br/>triliumnext-mcp"]
    B2["Sin MCP<br/>API ETAPI desde PowerShell<br/>o copiar y pegar"]
    OB[("Obsidian<br/>bóveda Markdown")]
    TR[("Trilium en el servidor<br/>bitácora PI-1")]
    IA --> A1 --> OB
    IA --> A2 --> OB
    IA --> B1 --> TR
    IA --> B2 --> TR
```
| Herramienta | Con MCP | Sin MCP |
|---|---|---|
| Trilium | Servidor `triliumnext-mcp`, que usa la API ETAPI | Llamadas a ETAPI desde PowerShell o `curl`; exportar la nota a Markdown; copiar y pegar |
| Obsidian | Servidor `filesystem` sobre la carpeta de la bóveda, o el servidor MCP del plugin *Local REST API with MCP* | La bóveda ya está en GitHub: la IA lee el repositorio o se le adjuntan archivos |

### Decisión y arquitectura (ADR-006)
Trilium trae desde la versión 0.103.0 un servidor MCP integrado (Opciones → IA / LLM), pero su propia descripción avisa de que el endpoint **solo es accesible desde localhost**, así que no sirve para la instancia del servidor, que está detrás de Nginx Proxy Manager. Por eso se eligió un servidor MCP externo que usa ETAPI por HTTPS. Para Obsidian se probaron dos servidores: `filesystem` (sin plugin, sin necesidad de tener Obsidian abierto) y el plugin *Local REST API with MCP* (entiende Obsidian, pero exige tenerlo abierto). Como arquitectura base se eligió `filesystem` por ser más sencillo.

```mermaid
flowchart LR
    subgraph PC["Portátil Windows 11"]
        CD["Claude Desktop<br/>(cliente MCP)"]
        SRV1["triliumnext-mcp<br/>npx, Node.js v22<br/>transporte stdio"]
        SRV2["server-filesystem<br/>npx, Node.js v22<br/>carpeta C:/PI"]
        CFG[("claude_desktop_config.json<br/>servidores, token y permisos")]
        VAULT[("Bóveda de Obsidian")]
    end
    subgraph VPS["Servidor (VPS, Debian 13)"]
        NPM["Nginx Proxy Manager<br/>HTTPS + Let's Encrypt"]
        TRI["Trilium<br/>API ETAPI /etapi"]
        VOL[("trilium-data<br/>bitácora PI-1")]
    end
    GH[("GitHub<br/>DOCUMENTACION-PI-ASIR")]
    CFG -.-> SRV1
    CFG -.-> SRV2
    CD --> SRV1
    CD --> SRV2
    SRV2 --> VAULT
    SRV1 -->|"HTTPS + token"| NPM
    NPM -->|"HTTP trilium:8080"| TRI
    TRI --- VOL
    VAULT <-->|"plugin Git"| GH
```
Claude Desktop arranca los servidores a partir de `claude_desktop_config.json`. El de Trilium llama a ETAPI con un token; el de Obsidian lee y escribe en la carpeta de la bóveda y el plugin Git la sincroniza con GitHub.

### Trilium con MCP
Servidor: `triliumnext-mcp`, que se ejecuta con `npx`, habla con ETAPI y admite permisos de solo lectura o de lectura y escritura.

1. **Copia de seguridad previa** de la bitácora con `backup-trilium.sh`, porque el conector puede modificarla. El primer intento falló con *Permission denied* (el script perdió el permiso de ejecución al subirlo desde Windows); se arregla con `chmod +x`.
2. **Token de ETAPI:** Opciones → ETAPI → Crear nuevo token, con el nombre `claude-mcp`. Trilium guarda solo el hash y lo muestra una única vez.
3. **Node.js:** `node -v` devuelve v22.14.0.
4. **Configuración en Claude Desktop:** Ajustes → Aplicación de escritorio → Extensiones → Servidores MCP locales → Editar configuración, que abre `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "trilium": {
      "command": "npx",
      "args": ["triliumnext-mcp"],
      "env": {
        "TRILIUM_API_URL": "https://trilium.trixieando.es/etapi",
        "TRILIUM_API_TOKEN": "<token de ETAPI>",
        "PERMISSIONS": "READ"
      }
    }
  }
}
```
`PERMISSIONS` fija el nivel de acceso: `READ` solo busca y lee; `READ;WRITE` permite también crear y editar. Se empezó con `READ` y se cambió a `READ;WRITE` solo para la prueba de escritura.

5. **Comprobación:** tras cerrar Claude Desktop del todo y abrirlo, el servidor aparece *En ejecución*. **Lectura:** se pidió buscar el ADR-005 y resumirlo, y devolvió contexto, decisión, alternativas y consecuencias. **Escritura:** se pidió crear una nota hija de «Actas de reuniones» con la herramienta *Create note*, y la nota apareció en la bitácora del servidor, lo que confirma que la escritura llegó a él.

### Obsidian con MCP: dos formas
**Forma 1: servidor `filesystem`** (`@modelcontextprotocol/server-filesystem`), el servidor de referencia del proyecto MCP. Solo puede acceder a las carpetas que se le pasan como argumento:
```json
"obsidian": {
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\PI"]
}
```
En JSON las barras invertidas se escriben dobles. Pruebas: **lectura** (listó la carpeta con `.git`, `.obsidian`, `deploy` y `docs` y resumió el README) y **escritura** (creó `prueba-mcp.md` en `docs`, y la nota apareció en Obsidian). Los cambios son archivos normales de la bóveda: se suben con el plugin Git (*Commit all changes* y *Push*) y aparecen en GitHub.

**Forma 2: plugin *Local REST API with MCP*** (Adam Coddington). Abre en el propio Obsidian un servidor local con API REST y servidor MCP en `https://127.0.0.1:27124/mcp/`. Claude Desktop no se conecta directamente a MCP por HTTP, así que se usa el puente `mcp-remote`:
```json
"obsidian-localrest": {
  "command": "npx",
  "args": ["-y", "mcp-remote", "https://127.0.0.1:27124/mcp/",
           "--header", "Authorization:${OBSIDIAN_AUTH}"],
  "env": {
    "OBSIDIAN_AUTH": "Bearer <clave de API del plugin>",
    "NODE_TLS_REJECT_UNAUTHORIZED": "0"
  }
}
```
- La clave va en `OBSIDIAN_AUTH` con la palabra `Bearer` delante, y la cabecera se escribe sin espacios alrededor de los dos puntos.
- El certificado del plugin es **autofirmado**: `NODE_TLS_REJECT_UNAUTHORIZED=0` evita el error. Como la conexión es solo con `127.0.0.1` se aceptó para la prueba; lo más limpio sería confiar en el certificado en el sistema.
- Pruebas: listó la raíz de la bóveda, leyó el README, creó `prueba-localrest.md`, le **añadió texto al final** y la leyó completa. A diferencia de `filesystem`, no muestra `.git` ni `.obsidian`.

| Aspecto | `filesystem` | Local REST API with MCP |
|---|---|---|
| Requisitos | Node.js | Node.js, el plugin y Obsidian abierto |
| Alcance | Cualquier archivo de la carpeta indicada, incluidas `.git` y `.obsidian` | Solo las notas, con funciones propias de Obsidian (búsqueda, etiquetas, comandos) |
| Secretos | Ninguno | Clave de API del plugin |
| Problema encontrado | No modifica archivos existentes (error 12) | Certificado autofirmado |

### Sin MCP
Sin MCP la IA no actúa directamente sobre las herramientas, pero se puede trabajar con ellas con otros medios.

- **Trilium con ETAPI desde PowerShell.** Es la misma API que usa el conector, llamada directamente con un token propio (`script-etapi`, distinto del de Claude). El token se guarda sin mostrarlo con `Read-Host -AsSecureString`.
```powershell
$s = Read-Host "Token" -AsSecureString
$env:TRILIUM_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
# Información de la aplicación (devuelve la versión 0.108.0)
Invoke-RestMethod -Uri "https://trilium.trixieando.es/etapi/app-info" -Headers @{Authorization=$env:TRILIUM_TOKEN}
# Búsqueda de notas
Invoke-RestMethod -Uri "https://trilium.trixieando.es/etapi/notes?search=ADR-006" -Headers @{Authorization=$env:TRILIUM_TOKEN}
# Crear una nota hija de "Bitácora PI-1"
$body = @{ parentNoteId="ID_DE_LA_NOTA_PADRE"; title="Prueba ETAPI sin MCP"; type="text"; content="<p>Nota creada con ETAPI, sin MCP.</p>" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "https://trilium.trixieando.es/etapi/create-note" -Headers @{Authorization=$env:TRILIUM_TOKEN} -ContentType "application/json" -Body $body
Remove-Item Env:TRILIUM_TOKEN   # al terminar, se borra la variable
```
- **Obsidian sin MCP.** La bóveda ya está en GitHub: se edita en Obsidian, se hace commit y push, y la IA lee el repositorio (conector de GitHub, Claude Code o archivos adjuntos). Lo que proponga se aplica a los archivos y llega a Obsidian con *Git: Pull*.
- **Otras opciones:** exportar una nota de Trilium como Markdown y adjuntarla al chat, o copiar y pegar texto en los dos sentidos.

| Vía | Ventajas | Inconvenientes |
|---|---|---|
| Con MCP | La IA consulta y actualiza la documentación durante la conversación, sin copiar y pegar | Requiere configuración, Node.js y permisos que hay que cuidar; el token da acceso a la herramienta |
| Sin MCP | No expone ningún token ni carpeta; la persona controla qué ve la IA | Más manual: hay que adjuntar, pegar o publicar en GitHub |

### Claude documentando su propia integración
Con los dos conectores activos, Claude escribió directamente en la bóveda y en la bitácora, sin copiar nada a mano:

- **En la bóveda (conector de Obsidian):** nueva página `docs/mcp.md` con la guía del conector, plantilla `deploy/mcp/claude_desktop_config.ejemplo.json` sin token, y cambios en `docs/architecture.md` (ADR-006 y nota de seguridad), `docs/README.md` y `docs/SUMMARY.md` para que salga en el menú de GitBook. Después se hizo commit y push.
- **En la bitácora (conector de Trilium):** el ADR-006 en la nota «ADRs» y tres filas nuevas en el registro de errores.
- **Limitación:** el servidor `filesystem` de esta instalación no podía modificar archivos que ya existían («was replaced while it was being opened»); crear archivos nuevos sí funcionaba. Se resolvió moviendo el original a una carpeta fuera del repositorio y escribiendo uno nuevo en su sitio, así que queda copia de cada original.
- **Revisión humana:** todo lo que escribe la IA se revisa antes de darlo por bueno, en Obsidian, en el historial de Git y en la web de Trilium.

### Seguridad y buenas prácticas
- **El token de ETAPI es un secreto:** con escritura permite leer y modificar toda la bitácora. No se sube al repositorio (solo hay una plantilla con valor de ejemplo) ni debe salir en capturas.
- **El token no pasa por el segundo factor:** aunque Trilium tiene TOTP activado, el conector entró sin pedir código. Por eso se protege como una contraseña.
- **Permisos mínimos:** se empezó con `READ` y la escritura se activó solo para las pruebas.
- **Un token por uso:** `claude-mcp` para el conector y `script-etapi` para el script, para poder revocarlos por separado en Opciones → ETAPI. Se revoca o sustituye el token si se ha expuesto o ya no hace falta.
- **Copia previa** de la bitácora antes de dar permisos de escritura.
- **La clave del plugin de Obsidian** da acceso a toda la bóveda por la API: se trata igual que el token. El servidor solo escucha en `127.0.0.1`.
- **Acceso acotado:** `filesystem` solo ve la carpeta indicada, pero dentro de ella también `.git` y `.obsidian`; lo ideal es limitarlo a la carpeta de la bóveda.
- **Datos:** el contenido de las notas que lee la IA pasa a formar parte de la conversación.

### Decisión (ADR-006) y registro de errores
**ADR-006: conector MCP entre Claude y Trilium** (17-12-2026, aceptada). *Decisión:* `triliumnext-mcp` por ETAPI con un token dedicado y permisos `READ`, que pasan a `READ;WRITE` solo en la prueba de escritura; para Obsidian, el servidor `filesystem` sobre la bóveda. *Descartado:* el MCP integrado de Trilium (solo localhost) y el plugin Local REST API como vía principal (obliga a tener Obsidian abierto), aunque se probó después como alternativa. *Consecuencias:* necesita Node.js y Claude Desktop; el token es un secreto que se revoca al terminar; la IA puede modificar la bitácora, por lo que hay copia previa y permisos mínimos.

| Error | Causa | Solución |
|---|---|---|
| 10. *Permission denied* al ejecutar `backup-trilium.sh` | El script perdió el permiso de ejecución al subirlo desde Windows | `chmod +x backup-trilium.sh` (o `bash backup-trilium.sh`) |
| 11. Secretos visibles en las capturas | Las capturas se hicieron con el token abierto en pantalla | Ocultarlos en las capturas, guardar el token con `Read-Host -AsSecureString` y revocarlo al terminar |
| 12. `filesystem` no modifica archivos existentes | Limitación del servidor en esta instalación | Mover el original a una carpeta de copias y escribir uno nuevo |
| 13. `winget` no instala desde PowerShell de administrador | El paquete se instala en el ámbito de usuario | Abrir PowerShell sin elevar y repetir; al final `uv` no hizo falta, porque el plugin trae su propio servidor MCP |

### Limitaciones y conclusiones
- Funciona en Claude Desktop con Node.js, no en la versión web ni en el móvil, y depende de que el servidor y Nginx Proxy Manager estén en marcha.
- `triliumnext-mcp` es un proyecto de terceros que sus autores describen como prototipo para desarrolladores: de ahí la copia previa y los permisos mínimos.
- **Conclusión:** tanto Trilium como Obsidian se pueden unir a una IA con y sin MCP, y Obsidian se probó con dos servidores MCP distintos. Con MCP, Claude lee y escribe directamente y puede mantener su propia documentación. Sin MCP, el sistema sigue funcionando con GitHub, ETAPI o copiando y pegando, con menos automatización pero sin exponer ningún acceso. Para la práctica: `triliumnext-mcp` para Trilium y `filesystem` para Obsidian.

## Problemas y soluciones
| Problema | Causa | Solución |
|---|---|---|
| `wsl --version` decía que WSL no estaba instalado y `docker` no se reconocía | Docker Desktop usa WSL 2 como motor y WSL no estaba instalado | `wsl --install`, crear el usuario de Ubuntu, reiniciar y comprobar con `wsl -l -v` |
| Al pegar el `docker-compose.yml` en PowerShell las líneas salían desordenadas | La consola no gestiona bien el pegado de varias líneas | Crear el fichero con `notepad docker-compose.yml` y comprobarlo con `type`. En la consola, solo comandos de una línea |
| Trilium no respondía en `localhost:8080` tras reiniciar el equipo | Docker Desktop no estaba iniciado | Abrir Docker Desktop y esperar a que el motor esté en marcha. Quedó como procedimiento en la bitácora y en el manual de usuario |
| Certbot falló al crear el *Proxy Host* de Trilium y al reintentar decía que el dominio ya estaba en uso | El registro DNS se actualizó después del primer intento, y reintentar desde *Add* duplicaba el dominio | Editar el *Proxy Host* ya creado (quedó como HTTP Only) y pedir el certificado desde su pestaña SSL |
| Al instalar la aplicación de GitBook, GitHub mostró un error y al recargar, `Failed to exchange GitHub OAuth code` | Fallo temporal de GitHub; el código OAuth de la página de retorno es de un solo uso y al recargar se reutilizaba | Comprobar en GitHub que no quedó nada instalado y repetir Git Sync → Set up desde el principio |
| Git Sync decía `gitbook-docs.yaml does not exist on this branch` y el botón Sync estaba desactivado | Con Git Sync a nivel de sitio, el repositorio necesita en la raíz el archivo que describe la estructura | Crear `gitbook-docs.yaml` y subirlo a `main` desde GitHub. No usar *Swap direction* |
| La sincronización fallaba con `root site spaces must include exactly one site space with default: true` | El archivo definía un solo espacio, pero sin marcarlo como principal | Añadir `default: true` al espacio y volver a sincronizar |

## Cómo lo comprobé
- `docker ps` muestra el contenedor `trilium` en estado **Up** y **healthy**, y `http://localhost:8080` abre el asistente de Trilium.
- Los datos están en `trilium-data` y se conservan al recrear el contenedor.
- Creé una nota de prueba en Obsidian, la publiqué con el plugin Git y apareció en `docs/` con el mensaje de commit que genera el plugin.
- GitHub dibuja los diagramas Mermaid de `docs/`, y Trilium los dibuja con la vista previa activada.
- Tras activar el 2FA, el estado en las opciones es **Activa** con 8 de 8 códigos de recuperación; al refrescar, el inicio de sesión pide contraseña y código de un solo uso, y con ambos se accede a la bitácora con todo su contenido.

## Resultado
Un repositorio con documentación técnica en `docs/`, una bitácora en Trilium con decisiones, errores y actas, y un flujo de trabajo en el que Obsidian publica en GitHub con dos órdenes.

## Lo aprendido
- **Docs as Code:** la documentación en Markdown tiene historial, autor y fecha en cada cambio; en un documento de Word hay que guardar copias y compararlas a mano.
- **Diagramas como código:** Mermaid se versiona con el resto y no hay imágenes que rehacer.
- **Reproducibilidad:** si los comandos están comprobados y en bloques de código, otra persona replica el despliegue siguiendo solo el texto.
- **Un servicio por carpeta:** cada servicio Docker vive en `stacks/<servicio>` con su `docker-compose.yml` y sus datos, lo que facilita copias de seguridad y migraciones (ADR-002).
- **Límites del montaje:** un solo equipo y un usuario, sin colaboración en tiempo real, sin alta disponibilidad y con copias manuales.
- **Un solo origen de verdad:** GitBook solo muestra lo que hay en Git (ADR-004); si se editara en GitBook habría que hacer **Git: Pull** en Obsidian para no pisar cambios.
- **Servicios detrás del proxy:** un contenedor sin puertos publicados y con el HTTPS en Nginx Proxy Manager es más seguro que abrir el 8080, pero depende del DNS, del proxy y del servidor (ADR-003). Si se empezara con una instancia vacía, habría que crear el usuario de Trilium justo al activar el proxy, porque el asistente de alta se lo muestra a quien llegue primero.
- **Segundo factor:** una contraseña robada o filtrada ya no basta para entrar a Trilium (ADR-005), pero pasa a depender del móvil y de los códigos de recuperación, que no vuelven a mostrarse. Trilium no tiene cuentas ni roles: el 2FA protege la única cuenta y, si se pierden a la vez el móvil y los códigos, la documentación oficial no describe cómo recuperar el acceso.
- **Mejoras futuras:** copia de seguridad programada y revisión automática de la documentación con un flujo de GitHub Actions.

## Preguntas que pueden salir
| Pregunta | Respuesta |
|---|---|
| ¿Qué es MCP? | Un protocolo abierto para que una IA use herramientas externas (buscar, leer, escribir). El cliente es Claude Desktop y los servidores son programas locales que se ejecutan con `npx` |
| ¿Por qué no se usó el MCP integrado de Trilium? | Su endpoint solo es accesible desde localhost y la instancia está en un servidor detrás de un proxy, así que se usó un servidor externo por ETAPI con HTTPS |
| ¿Qué riesgos tiene dar acceso a una IA a la documentación? | El token o la clave dan acceso total a la herramienta y no pasan por el segundo factor; se mitigan con permisos mínimos, un token por uso, copia previa, revocación y revisión humana de lo que escribe |
| ¿Qué diferencia hay entre `filesystem` y el plugin de Obsidian? | `filesystem` ve cualquier archivo de la carpeta (también `.git`) y no necesita Obsidian abierto; el plugin entiende Obsidian (búsqueda, etiquetas, comandos) pero exige tenerlo abierto y usa una clave de API |
| ¿Se puede unir una IA a Trilium sin MCP? | Sí: la API ETAPI llamada desde PowerShell o `curl` con un token, o exportar a Markdown y pegar |
| ¿Qué es Docs as Code? | Tratar la documentación como código: Markdown en el repositorio, con control de versiones, revisión y diagramas escritos como texto |
| ¿Por qué Trilium y Obsidian? | Se ponen en marcha rápido y sin base de datos aparte. Trilium se autohospeda con Docker como bitácora y Obsidian edita Markdown que se versiona con Git |
| ¿Por qué no BookStack o Wiki.js? | Son mejores para una wiki de equipo, pero necesitan una base de datos aparte (MySQL o MariaDB, y PostgreSQL) y más configuración |
| ¿Qué es un ADR? | Un registro de decisión de arquitectura: contexto, decisión, alternativas descartadas y consecuencias |
| ¿Cómo se hace la copia de seguridad de Trilium? | Se para el servicio y se copia la carpeta `trilium-data` |
| ¿Qué hace falta para exponer Trilium a Internet? | Un proxy inverso con TLS y una contraseña robusta, porque por defecto sirve por HTTP sin cifrar. En el servidor lo hace Nginx Proxy Manager con Let's Encrypt |
| ¿Por qué Trilium en el servidor no publica ningún puerto? | Porque solo debe entrarse por el proxy, que pone el HTTPS. Si publicara el 8080 se podría saltar el proxy y entrar sin cifrar |
| ¿Cómo se llevó la bitácora al servidor? | Se empaquetó `trilium-data`, se copió con `scp` y se descomprimió en `/stacks/trilium` antes de levantar el contenedor, para no perder lo documentado |
| ¿Para qué sirve el registro A del subdominio? | Para que el navegador y Let's Encrypt encuentren el servidor; sin él, no se valida el dominio |
| ¿Qué es GitBook y cómo se conecta al repositorio? | Un servicio que publica documentación como sitio web. Con Git Sync lee `docs/` de la rama `main`, así que cada `push` actualiza el sitio |
| ¿Por qué GitHub → GitBook y no al revés? | Porque la fuente de verdad es Git (Docs as Code). *Swap direction* habría sustituido el contenido del repositorio por el de GitBook, que estaba vacío |
| ¿Qué hace `gitbook-docs.yaml`? | Describe la estructura del sitio: espacios, título y carpeta de contenido. Debe marcar un único espacio como principal con `default: true` |
| ¿Qué es TOTP y por qué protege mejor que solo la contraseña? | Un código de 6 dígitos que la aplicación del móvil y el servidor calculan a la vez a partir de un secreto compartido y de la hora, y que cambia cada pocos segundos. Exige algo que se sabe y algo que se tiene; una contraseña robada ya no basta, y el código caduca |
| ¿Cómo se comparte el secreto con el móvil? | Una sola vez, al configurarlo, con un código QR (o el código manual). Por eso la captura del QR no debe publicarse |
| ¿Qué pasa si se pierde el móvil? | Se entra con la contraseña y un código de recuperación. Son 8, de un solo uso y no vuelven a mostrarse, así que deben guardarse fuera del móvil |
| ¿Puede uno bloquearse por activar el 2FA? | No al configurarlo: hasta que no se confirma un código válido, el TOTP no queda activado |
| ¿Qué versión de Trilium hace falta? | La 0.107.0 o superior, que es la primera que pide el segundo factor también en las aplicaciones de escritorio y móvil |
| ¿Para qué sirve `.obsidian/` en el `.gitignore`? | Para no subir la configuración local del editor al repositorio |
| ¿Por qué Trilium no se levanta tras reiniciar el equipo? | Porque Docker Desktop no ha arrancado todavía; hay que iniciarlo antes |

## Fuentes
- [Repositorio de esta práctica: DOCUMENTACION-PI-ASIR](https://github.com/leinadesp/DOCUMENTACION-PI-ASIR)
- [snowballons: docs-as-code-primer](https://github.com/snowballons/docs-as-code-primer)
- [GitHub: internal-documentation-example](https://github.com/github/internal-documentation-example)
- [Diátaxis](https://diataxis.fr)
- [Architecture Decision Records](https://adr.github.io)
- [TriliumNext: Trilium Notes](https://github.com/TriliumNext/Trilium)
- [Obsidian](https://obsidian.md)
- [obsidian-git: plugin Git para Obsidian](https://github.com/Vinzent03/obsidian-git)
- [BookStack](https://www.bookstackapp.com)
- [Wiki.js](https://js.wiki)
- [Atlassian: Confluence](https://www.atlassian.com/software/confluence)
- [Docker: documentación](https://docs.docker.com)
- [Microsoft: instalar WSL](https://learn.microsoft.com/windows/wsl/install)
- [Mermaid](https://mermaid.js.org)
- [Nginx Proxy Manager](https://nginxproxymanager.com)
- [Let's Encrypt](https://letsencrypt.org)
- [GitBook: Git Sync](https://gitbook.com/docs/docs-as-code/git-sync)
- [Trilium: autenticación multifactor con TOTP](https://docs.triliumnotes.org/user-guide/setup/server/mfa)
- [Trilium: MCP](https://docs.triliumnotes.org/user-guide/llm/mcp)
- [triliumnext-mcp](https://github.com/tan-yong-sheng/triliumnext-mcp)
- [Model Context Protocol: conectar servidores locales](https://modelcontextprotocol.io/docs/develop/connect-local-servers)
- [Servidor Filesystem MCP](https://www.npmjs.com/package/@modelcontextprotocol/server-filesystem)
- [Obsidian Local REST API with MCP](https://github.com/coddingtonbear/obsidian-local-rest-api)
- [mcp-remote](https://www.npmjs.com/package/mcp-remote)
- [Documentación publicada en GitBook](https://leinadesp.gitbook.io/leinadesp-docs/)
