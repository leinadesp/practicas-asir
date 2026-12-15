# PI-1. Documentación y gestión del conocimiento
<!-- etiquetas: Docs as Code, Markdown, Mermaid, GitHub, GitBook, Trilium, Obsidian, Docker, Compose, WSL 2, Nginx Proxy Manager, ADR -->
<!-- repo: https://github.com/leinadesp/DOCUMENTACION-PI-ASIR -->

> **Estado:** terminada y ampliada el 10-12-2026 y el 15-12-2026 (autenticación en dos pasos). Como el proyecto final sobre el que documentar aún no está asignado, documento el propio despliegue de Trilium y Obsidian, que servirá de entorno reutilizable para el proyecto intermodular. La ampliación del enunciado pidió dos cosas más: desplegar Trilium en un servidor online (sauron) y publicar el repositorio como un GitBook.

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
- [Documentación publicada en GitBook](https://leinadesp.gitbook.io/leinadesp-docs/)
