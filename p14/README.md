# P14. Portainer. Manual de uso
<!-- etiquetas: Portainer, Docker, Docker Compose, Stacks, GitOps, Portainer Agent, Nginx Proxy Manager, Let's Encrypt, LAMP, MariaDB, copias de seguridad, bastionado -->

> **Estado:** terminada (diciembre de 2026). Contiene los datos reales de la práctica, pero con valores genéricos: `IP_DEL_SERVIDOR` es el VPS principal e `IP_DE_MORDOR` la instancia de Oracle Cloud.

## Objetivo
Desplegar **Portainer CE** como interfaz web de administración de Docker, detrás de un proxy inverso y con certificado válido, aprender a usarlo a fondo y llevarlo a un entorno real:

1. Despliegue con Compose y con `docker run`, detrás de Nginx Proxy Manager (NPM) con HTTPS.
2. Manual de uso con 11 ejercicios guiados, comprobados cada uno también por la línea de comandos.
3. Escenario multicontenedor LAMP (Apache con PHP, MariaDB y phpMyAdmin).
4. Segundo escenario con Flask en lugar de PHP, publicado por subdominio y protegido con contraseña.
5. Segundo host administrado con **Portainer Agent**.
6. Bastionado, copia de seguridad con restauración probada y actualización.

## Cómo funciona
```mermaid
flowchart LR
    NAV["Navegador"] -->|HTTPS 443| NPM["Nginx Proxy Manager<br/>portainer.trixieando.es"]
    NPM -->|HTTPS 9443, red proxy| PT["Portainer CE<br/>(sin puertos publicados)"]
    PT -->|docker.sock| D1["Docker del servidor"]
    PT -->|"Agent 9001<br/>(secreto + cortafuegos)"| AG["Portainer Agent<br/>en mordor"]
    AG --> D2["Docker de mordor"]
```
Portainer no es más que una interfaz sobre la API de Docker: todo lo que hace tiene su equivalente en la CLI. El contenedor no publica ningún puerto en el servidor; solo se llega a él por la red interna `proxy`, a través de NPM. Para el segundo host, Portainer abre la conexión hacia el Agent, que escucha en el puerto 9001 y solo acepta a quien conozca un secreto compartido.

## Qué hice
1. **Subdominio.** Registro A `portainer` (TTL 1 hora) hacia la IP del servidor, en el panel del dominio `trixieando.es`.
2. **Despliegue con Compose** en `/stacks/portainer`: imagen `portainer-ce:lts`, volumen de datos y red externa `proxy`, sin `ports:`.
3. **Despliegue con `docker run`** para demostrar la persistencia: se crea el administrador, se borra el contenedor y se relanza con el mismo volumen; no vuelve a pedir el alta.
4. **Proxy Host en NPM** hacia `portainer:9443` (esquema https), con certificado de Let's Encrypt, Force SSL, HTTP/2 y WebSockets.
5. **Alta del administrador** con el *setup token* de los logs, usuario propio y contraseña de al menos 12 caracteres.
6. **Manual de uso** y 11 ejercicios: contenedor manual, logs/consola/stats, Duplicate/Edit, red y volumen, stack desde el editor web, stack desde Git, imagen propia, plantilla personalizada, usuarios y permisos, segundo host con Agent y limpieza.
7. **Escenario LAMP** (stack con Apache+PHP, MariaDB y phpMyAdmin) con un CRUD propio sobre la base `dbCiberTools` de la P8, y su **ampliación con Flask** (`flask14`): Apache como proxy inverso, Gunicorn, subdominio con HTTPS y contraseña.
   - Antes, una **prueba de App Templates** con WordPress.
8. **Portainer Agent** en mordor, con el puerto 9001 abierto solo a la IP del servidor y un `AGENT_SECRET` de 64 caracteres.
9. **Seguridad, copias y actualización:** `no-new-privileges`, opciones de Host → Setup, copia cifrada de la interfaz, copia en frío del volumen, restauración probada y actualización a la última versión de la rama LTS.

## Ejercicios guiados
Los 11 ejercicios se hacen solo desde la interfaz y después se comprueban con la CLI. Los puertos se reparten (8081 a 8087) para que no choquen. Los tres primeros bloques son los que más importan: son los que enseñan cómo piensa Portainer.

### Los más importantes
**Ejercicio 5. Stack desde el editor web.** Es el método recomendado para desplegar aplicaciones. Se crea `practica1` con MariaDB y Adminer, cargando la base `dbCiberTools` de la P8 desde una carpeta del host.
- Las contraseñas y el puerto van en *Environment variables*, no en el YAML.
- La ruta del SQL tiene que ser **absoluta** del host: una relativa se resolvería dentro del contenedor de Portainer.
- MariaDB necesita `--plugin-load-add=auth_ed25519` para cargar los usuarios del script.
- Error real: desplegar sin variables deja a MariaDB reiniciándose en bucle; se arregla desde el editor del stack con el modo avanzado, sin borrarlo.
- Adminer solo escucha en `127.0.0.1` y se usa por túnel SSH.

**Ejercicio 6. Stack desde Git (GitOps).** El `compose.yaml` vive en un repositorio público y Portainer lo despliega y lo mantiene actualizado. Se crea un *source* con la URL del repositorio, se activa el polling de 1 minuto y se despliega. Prueba: un commit que cambia `nginx:1.27-alpine` por `nginx:1.28-alpine` provoca un redespliegue automático sin tocar Portainer. Es la idea de infraestructura como código: la fuente de la verdad es Git.

**Ejercicio 9. Usuarios y permisos.** Se crea un equipo, un usuario estándar (no administrador), se le da acceso al entorno local y se cambia la propiedad del stack a *Restricted* para ese equipo. Al entrar con ese usuario en una ventana privada solo ve su stack y el apartado Administration no tiene nada debajo. Detalle clave: el equipo se crea antes que el usuario, y un usuario sin equipo no ve ningún entorno. Demuestra que el mismo Portainer enseña cosas distintas según quién entra.

**Ejercicio 4. Red y volumen.** Se crea una red con subred y gateway propios y un volumen, y se recrea el contenedor usándolos. Al modificar el `index.html` y pulsar *Recreate*, el cambio **sigue ahí**, porque vive en el volumen y no en el contenedor. Es la prueba de persistencia que más se pregunta.

**Ejercicio 8. Plantilla personalizada.** El stack del ejercicio 5 se convierte en plantilla y se despliega una segunda copia con otro nombre y otro puerto. Sin `container_name` en el compose, los contenedores toman el nombre del stack y las dos copias no chocan. Limitación de la versión usada: no se generan campos para las variables, así que se editan a mano en *Customize stack* y las contraseñas quedan en el YAML de esa copia.

### El resto, en breve
| Nº | Ejercicio | Qué se hace y qué enseña |
|---|---|---|
| 1 | Contenedor manual | Se crea un nginx con etiqueta, política `unless-stopped` y límite de 128 MB; `docker inspect` confirma cada valor |
| 2 | Logs, consola y stats | Se cambia el `index.html` desde la consola del contenedor y se ven peticiones en los logs, incluidos escáneres de Internet porque el puerto estaba publicado en todas las interfaces |
| 3 | Duplicate/Edit | Cambiar la configuración borra y recrea el contenedor, y se pierde lo escrito en su capa; Docker no edita contenedores existentes |
| 7 | Imagen propia | Build desde un `.tar` con Dockerfile y un `index.html`, y exportación de la imagen como `.tar` |
| 10 | Segundo host con Agent | Se desarrolla en el apartado del Agent: puerto 9001, secreto y cortafuegos |
| 11 | Limpieza | Se eliminan stacks, contenedores, imágenes sin uso, caché y redes de prácticas anteriores, sin borrar volúmenes automáticamente |

## Escenarios multicontenedor: LAMP con PHP y con Flask
### Qué es un escenario multicontenedor y por qué se hace así
Una aplicación real casi nunca es un solo programa: hay un servidor web, una base de datos y herramientas de administración. En Docker cada contenedor lleva **un solo servicio**, y la aplicación se forma conectando varios contenedores. Eso permite actualizar, reiniciar o sustituir cada pieza por separado (cambiar PHP por Python sin tocar la base de datos, por ejemplo) y ver en los logs quién falla. Lo que une las piezas es un **stack** de Compose: un único fichero `compose.yaml` que describe contenedores, redes y volúmenes y que Portainer despliega con un clic.

El escenario que pide la práctica es una pila **LAMP** con tres servicios y un CRUD (crear, leer, actualizar y borrar registros) sobre la base `dbCiberTools` de la P8:

| Servicio | Imagen | Para qué sirve | ¿Publica puerto? |
|---|---|---|---|
| `db` | `mariadb:11` | Guarda los datos en el volumen `lamp14_db` y carga el SQL inicial | No, solo lo ven los otros contenedores |
| `web` | `lamp-php:1.0` (propia) | Apache con PHP: la aplicación CRUD | `127.0.0.1:8086`, por túnel SSH |
| `phpmyadmin` | `phpmyadmin:5` | Administrar la base desde el navegador | `127.0.0.1:8093`, por túnel SSH |

### Las ideas clave del `compose.yaml`
```yaml
services:
  db:
    image: mariadb:11
    restart: unless-stopped
    command: --plugin-load-add=auth_ed25519      # lo exige el SQL de dbCiberTools
    environment:
      MARIADB_ROOT_PASSWORD: ${DB_ROOT_PASSWORD}  # valores en "Environment variables" del stack
      MARIADB_DATABASE: dbCiberTools
      MARIADB_USER: webapp
      MARIADB_PASSWORD: ${DB_PASSWORD}
    volumes:
      - lamp14_db:/var/lib/mysql                  # los datos sobreviven al contenedor
      - /stacks/lamp14/sql:/docker-entrypoint-initdb.d:ro   # SQL inicial, ruta absoluta
    healthcheck:
      test: ["CMD", "healthcheck.sh", "--connect", "--innodb_initialized"]
      interval: 10s
      retries: 10
  web:
    image: lamp-php:1.0
    depends_on:
      db:
        condition: service_healthy                # espera a que la base esté lista
    environment:
      DB_HOST: db                                 # el nombre del servicio es el nombre de red
      DB_NAME: dbCiberTools
      DB_USER: webapp
      DB_PASSWORD: ${DB_PASSWORD}
    ports:
      - "127.0.0.1:8086:80"                       # solo local
  phpmyadmin:
    image: phpmyadmin:5
    depends_on:
      - db
    environment:
      PMA_HOST: db
    ports:
      - "127.0.0.1:8093:80"
volumes:
  lamp14_db:
```
- **Red automática y DNS por nombre.** Compose crea una red para el stack y mete en ella los tres contenedores. Dentro, cada servicio se encuentra por su nombre: la web se conecta a `db`, no a una IP, y no hace falta saber qué dirección le tocó.
- **La base no publica ningún puerto.** Solo es alcanzable desde los otros contenedores de la red del stack; desde Internet o desde el propio host no se puede llegar a ella.
- **`127.0.0.1:` delante del puerto** hace que el servicio escuche solo en el propio servidor. Sin ese prefijo, `8086:80` lo abriría a todo Internet. Para verlo se usa un túnel SSH.
- **`depends_on` con `service_healthy`.** `depends_on` a secas solo espera a que el contenedor *arranque*, y MariaDB tarda en estar lista. El `healthcheck` comprueba que acepta conexiones y la web no arranca hasta entonces.
- **Volumen con nombre.** Los datos viven en `lamp14_db`, no en el contenedor: se puede recrear la base sin perderlos.
- **Carga inicial.** Todo `.sql` de `/docker-entrypoint-initdb.d` se ejecuta *solo la primera vez*, cuando el volumen está vacío. Por eso la ruta es del host y absoluta (en un stack del editor web una relativa se resolvería dentro del contenedor de Portainer).
- **Variables de entorno.** Las contraseñas no se escriben en el YAML sino en *Environment variables* del stack (`${DB_PASSWORD}`); la misma variable se usa en `db` y en `web`, que es lo que evita el error de contraseña distinta.
- **Imagen propia.** La oficial `php:apache` no trae la extensión `pdo_mysql`, así que se construye `lamp-php:1.0` con ella y con el CRUD dentro.

### Qué crea Portainer al desplegarlo
Al pulsar *Deploy the stack*, Compose crea una red, un volumen y tres contenedores, todos con el nombre del stack por delante (`<stack>_default`, `<stack>_lamp14_db`, `<stack>-db-1`…). Por eso un stack no se puede renombrar: el nombre ya está en los recursos. Desde Portainer, el stack se puede parar, editar y actualizar entero, que es lo que lo diferencia de contenedores sueltos.
```bash
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'       # db healthy, web y phpmyadmin running
docker network ls | grep default                                      # red propia del stack
docker volume ls                                                      # volumen de la base de datos
docker exec -it <stack>-db-1 mariadb -uwebapp -p dbCiberTools -e 'SELECT COUNT(*) FROM herramientas;'
```

### Del LAMP con PHP al LAMP con Flask
En las siglas LAMP la «P» puede ser PHP, Perl o Python, así que con Flask la pila sigue siendo LAMP. Se mantiene la misma base y phpMyAdmin, pero cambian dos cosas: la aplicación es Python y Apache pasa a ser un **proxy inverso** delante de ella, para publicarla con un subdominio y HTTPS.

| Aspecto | `lam14` (PHP) | `flask14` (Python) |
|---|---|---|
| Aplicación | `index.php` en la imagen `lamp-php:1.0` | `app.py` con Flask y PyMySQL, imagen `flask-app:1.0` |
| Servidor web | Apache con PHP en el mismo contenedor | Apache `httpd:2.4` como proxy inverso y la app con Gunicorn |
| Servicios | 3 contenedores | 4 contenedores: apache, app, db y phpmyadmin |
| Acceso al CRUD | Túnel SSH al 8086 | `https://flask.trixieando.es` por NPM, con Let's Encrypt y contraseña |
| phpMyAdmin | `127.0.0.1:8093` por túnel | `127.0.0.1:8095` por túnel |

```mermaid
flowchart LR
    NAV["Navegador"] -->|HTTPS| NPM["NPM<br/>flask.trixieando.es<br/>+ Access List"]
    NPM -->|HTTP, red proxy| AP["Apache 2.4<br/>proxy inverso"]
    AP -->|HTTP 8000| FL["Gunicorn + Flask"]
    FL -->|SQL 3306| DB[("MariaDB<br/>dbCiberTools")]
    PMA["phpMyAdmin<br/>127.0.0.1:8095"] -->|SQL| DB
```
- Ni Apache, ni la app, ni la base publican puertos en el servidor: Apache solo se alcanza por la red `proxy`, y la app y la base, por la red interna del stack. El único puerto publicado es el 8095 de phpMyAdmin, en `127.0.0.1`.
- La imagen de Apache activa `proxy_module` y `proxy_http_module` e incluye un fichero que reenvía todo a Gunicorn. La app corre con un usuario sin privilegios y versiones fijas de Flask, Gunicorn y PyMySQL.
- Las contraseñas se leen de variables definidas en el stack de Portainer, no del YAML; la base espera a estar `healthy` antes de arrancar la app.
- `app.py` usa consultas parametrizadas, valida el tipo contra una lista, avisa si la letra o el nombre ya existen y escribe en el pie el sistema desde el que se sirve.
- **Pruebas:** alta, edición, duplicado y borrado desde la web; un dato creado en la web aparece en phpMyAdmin y al revés; una consulta SQL por tipo (suma 29 con las filas de prueba); la clave primaria rechaza una letra repetida; limpieza hasta volver a las 26 filas.
- **Linux y Apache:** el pie de la web muestra Debian 13 y el kernel del host, porque los contenedores comparten kernel. La cabecera `Server` del navegador es la de NPM; el Apache de detrás se consulta con `docker exec flask14-apache-1 httpd -M`.
- **Protección:** la app no tiene login y la web es pública, así que se añade una **Access List de NPM** (autenticación básica) al Proxy Host; sin credenciales el servidor responde 401, sin tocar el código.

### Prueba de App Templates: WordPress
Las App Templates solo se explican en el enunciado, así que se prueba una. La plantilla de WordPress es de tipo stack (WordPress y MySQL) y solo pide el nombre del stack y la contraseña de root.
- No hay campo para el puerto: Docker asigna uno aleatorio que **cambia cada vez que se recrea el contenedor**. Error real: se probó el puerto previsto y no respondía; se mira con `docker ps`.
- Se instala WordPress, se crea y publica una entrada y se borra el stack enseguida. *Remove* no elimina los volúmenes: se borran después desde Volumes, junto con tres anónimos sin uso.
- Conclusión: sirve para probar una aplicación, no para dejarla (sin HTTPS, puerto aleatorio y fuera de la red `proxy`).

## Comandos y configuración clave
### Compose de Portainer
```yaml
# /stacks/portainer/compose.yaml
services:
  portainer:
    image: portainer/portainer-ce:lts
    container_name: portainer
    restart: unless-stopped
    security_opt:
      - no-new-privileges:true
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - portainer_data:/data
    networks:
      - proxy        # sin "ports:", solo se entra por NPM
volumes:
  portainer_data:
networks:
  proxy:
    external: true
```
- Sin `ports:` el contenedor no abre nada en el servidor. Un `9443:9443` a secas lo expondría a Internet y se saltaría el proxy.
- Con Compose el volumen se llama `portainer_portainer_data` (lleva delante el nombre del proyecto); con `docker run`, `portainer_data`. Son volúmenes distintos.

```bash
docker network ls | grep proxy
mkdir -p /stacks/portainer && cd /stacks/portainer
docker compose config          # valida el YAML
docker compose up -d
docker compose ps
```

### Mismo contenedor con `docker run`
```bash
docker run -d --name portainer \
  --restart unless-stopped \
  --network proxy \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v portainer_data:/data \
  portainer/portainer-ce:lts
```

### Setup token y contraseña olvidada
```bash
docker logs portainer --tail 20          # el token es la línea setup_token=
docker restart portainer                 # si pasan 5 minutos sin crear el usuario

# Contraseña de administrador perdida
cd /stacks/portainer
docker compose down
docker run --rm -v portainer_portainer_data:/data portainer/helper-reset-password
docker compose up -d
```

### Proxy Host en NPM
| Campo | Valor |
|---|---|
| Domain Names | `portainer.trixieando.es` |
| Scheme | `https` |
| Forward Hostname / Port | `portainer` / `9443` |
| Block Common Exploits | activado |
| Websockets Support | activado |
| SSL | certificado nuevo de Let's Encrypt, Force SSL y HTTP/2 |

### Equivalencias entre la interfaz y la CLI
| En Portainer | Comando Docker |
|---|---|
| Containers → Logs | `docker logs -f` |
| Containers → Console | `docker exec -it <c> sh` |
| Containers → Stats | `docker stats` / `docker top` |
| Containers → Duplicate/Edit | `docker rm -f` + `docker run` con nuevos parámetros |
| Images → Pull / Build | `docker pull` / `docker build` |
| Images → Export / Import | `docker save` / `docker load` |
| Networks → Add | `docker network create` |
| Volumes → Add | `docker volume create` |
| Stacks → Add stack | `docker compose up -d` |
| Events | `docker events` |

### Stack con MariaDB y Adminer (ejercicio 5)
```yaml
# Los valores sensibles se rellenan en "Environment variables" del stack, no en el YAML
services:
  db:
    image: mariadb:lts
    restart: unless-stopped
    command: --plugin-load-add=auth_ed25519   # lo exige el DCL de dbCiberTools
    environment:
      MARIADB_ROOT_PASSWORD: ${MARIADB_ROOT_PASSWORD}
      MARIADB_DATABASE: ${MARIADB_DATABASE}
      MARIADB_USER: ${MARIADB_USER}
      MARIADB_PASSWORD: ${MARIADB_PASSWORD}
    volumes:
      - db_data:/var/lib/mysql
      - /stacks/practica1/sql:/docker-entrypoint-initdb.d:ro   # ruta absoluta del host
  adminer:
    image: adminer
    restart: unless-stopped
    ports:
      - "127.0.0.1:${ADMINER_PORT}:8080"      # solo local, se entra por túnel SSH
volumes:
  db_data:
```

### GitOps (ejercicio 6)
El `compose.yaml` vive en un repositorio público de GitHub. En Portainer 2.45 se crea un *source* reutilizable con la URL del repositorio, se activa el *polling* (intervalo `1m`) en el source y se despliega el stack desde ahí. Al cambiar la imagen de `nginx:1.27-alpine` a `nginx:1.28-alpine` con un commit, el stack se redespliega solo en menos de un minuto.

### Portainer Agent en el segundo host
```bash
# En el segundo host: el puerto 9001 solo se abre a la IP del servidor
sudo iptables -I INPUT -p tcp -s IP_DEL_SERVIDOR --dport 9001 -j ACCEPT
# (y la misma regla de entrada en la Security List de Oracle Cloud, origen IP_DEL_SERVIDOR/32)

# Secreto: se lee sin que se vea ni quede en el historial
read -rsp "AGENT_SECRET: " AS; echo
echo "longitud: ${#AS}"      # debe salir 64
```
En el servidor se comprueba la conectividad con `timeout 3 bash -c '</dev/tcp/IP_DE_MORDOR/9001'` y en Administration → Environments → Add environment se elige Docker Standalone, **Agent**, nombre, `IP_DE_MORDOR:9001` y una etiqueta.

### Copia de seguridad y restauración probada
```bash
# Copia en frío del volumen, con Portainer parado
docker compose down
docker run --rm -v portainer_portainer_data:/data -v $(pwd):/backup alpine \
  tar czf /backup/portainer_data.tgz -C /data .
docker compose up -d

# Prueba: restaurar en un volumen nuevo y arrancar un Portainer de prueba solo en local
docker volume create portainer_restore_test
docker run --rm -v portainer_restore_test:/data -v $(pwd):/backup alpine \
  tar xzf /backup/portainer_data.tgz -C /data
docker run -d --name portainer-test -p 127.0.0.1:9100:9000 \
  -v portainer_restore_test:/data portainer/portainer-ce:lts
curl -s http://127.0.0.1:9100/api/system/status
```
La copia de la interfaz (Settings → Back up Portainer) se hace con *Password Protect* y da un `.tar.gz.encrypted` con usuarios, equipos, entornos y stacks, pero no con los contenedores.

## Problemas y soluciones
| Problema | Causa | Solución |
|---|---|---|
| Portainer se bloquea al crear el administrador | Pasaron más de 5 minutos desde el arranque | `docker restart portainer` y token nuevo |
| El stack de MariaDB se reinicia en bucle | Se desplegó sin variables de entorno y MariaDB no inicializa sin contraseña de root | Rellenar las variables (modo avanzado) y *Update the stack* |
| La carga del SQL de `dbCiberTools` falla | El script crea usuarios con `ed25519` y la imagen no carga el plugin | `command: --plugin-load-add=auth_ed25519` |
| El `./sql` del compose no se encuentra | En stacks del editor web las rutas relativas se resuelven dentro del contenedor de Portainer | Ruta absoluta del host |
| Se pierden los cambios hechos desde la consola | Duplicate/Edit borra y recrea el contenedor | Guardar lo importante en un volumen |
| «port is already allocated» | Puerto ocupado por un contenedor de otra práctica | Comprobar con `ss` o `docker ps` y elegir otro |
| Las variables de la plantilla no generan campos | Limitación de la versión usada | Escribirlas a mano en *Customize stack* (quedan en el YAML de esa copia) |
| El puerto de la plantilla no responde | Las App Templates asignan puertos aleatorios que cambian al recrear | `docker ps` para ver el actual; no dejarla desplegada |
| La web del LAMP dice `using password: NO` | El servicio web usaba una variable sin definir | Misma contraseña en los dos servicios |
| Agent «already paired» | El Agent arrancó sin secreto por escribir el valor dentro del prompt de `read` | Comprobar longitud 64 y que el log no avise de «not set»; si un secreto se ve en pantalla, se regenera |
| Un stack de la consola sale como *Limited* | Portainer no tiene su `compose.yaml` | Se puede ver y parar, pero para editarlo hay que crearlo desde Portainer |

## Cómo lo comprobé
- `docker compose ps` y `docker ps`: Portainer sin puertos publicados; `ss -tlnp` no muestra el 9443, 9000 ni 8000 en el host.
- `docker inspect` en cada ejercicio (política de reinicio, memoria, etiquetas, redes y volúmenes).
- Persistencia: se borra el contenedor y vuelve el login, no el alta.
- GitOps: el commit nuevo aparece en el stack y `docker ps` muestra la imagen nueva.
- Permisos: un usuario estándar solo ve el stack que se le asignó, y Administration no tiene opciones debajo.
- Agent: desde Home se entra en el segundo host y se navega por sus volúmenes con Browse.
- Copia: el Portainer de prueba migra la base de la versión anterior y lista los usuarios y equipos originales.

## Resultado
Portainer funcionando en un subdominio con HTTPS válido, sin puertos expuestos, administrando dos servidores Docker desde una sola interfaz, con usuarios con permisos limitados, copias hechas y una restauración que se ha probado de verdad.

## Lo aprendido
- Portainer es cómodo, pero **quien entra en él controla todo el Docker del host**: su contraseña vale lo mismo que la de root.
- Los datos viven en el volumen, no en el contenedor; por eso se puede recrear o actualizar sin perderlos.
- Una copia no sirve hasta que se ha probado a restaurar, y conviene hacerlo en un volumen aparte.
- Los secretos no van en el YAML del stack ni en capturas; si se ve uno, se rota.
- Publicar puertos en `127.0.0.1` y entrar por túnel SSH evita escáneres de Internet.

## Preguntas que pueden salir
**¿Qué implica montar `/var/run/docker.sock` en un contenedor?** Da acceso a la API de Docker: se pueden crear contenedores privilegiados y montar el sistema de ficheros del host, o sea, ser root en la máquina. Para hosts remotos se usa el Agent protegido con secreto y cortafuegos.

**¿Diferencia entre conectar un entorno por Agent y por Edge Agent?** Con el Agent, Portainer abre la conexión al puerto 9001 del host remoto, que tiene que ser alcanzable. Con el Edge Agent es el remoto quien inicia la conexión hacia Portainer, útil detrás de NAT o cortafuegos.

**¿Por qué un stack creado con `docker compose` en la consola aparece como *Limited*?** Porque Portainer lo detecta por las etiquetas de Compose, pero no tiene su fichero `compose.yaml`; sin él no puede editarlo ni redesplegarlo.

**¿Qué pasa con los datos si se borra el contenedor? ¿Y si se borra el volumen?** Con el contenedor no pasa nada. Con el volumen se pierden usuarios y ajustes y hay que repetir el alta con un setup token nuevo.

**¿Para qué sirve el setup token?** Evita que cualquiera que llegue a la web antes que el administrador cree el usuario y se quede con Docker.

**¿Por qué no se publica el puerto 9443?** Para que la única entrada sea el proxy con HTTPS válido y no quede otra puerta abierta a Internet.

**¿Cómo se comprueba una copia de seguridad?** Restaurándola en un volumen nuevo y arrancando un Portainer de prueba; si reconoce los usuarios, la copia vale.

## Fuentes
- [Documentación de Portainer](https://docs.portainer.io)
- [Imagen portainer-ce en Docker Hub](https://hub.docker.com/r/portainer/portainer-ce)
- [Imagen portainer/agent](https://hub.docker.com/r/portainer/agent)
- [Contenedor para restablecer la contraseña](https://hub.docker.com/r/portainer/helper-reset-password)
- [Referencia de la CLI de Docker](https://docs.docker.com/reference/cli/docker/)
- [Docker Compose](https://docs.docker.com/compose/)
- [Nginx Proxy Manager](https://nginxproxymanager.com)
- [Let's Encrypt](https://letsencrypt.org/docs/)
- [Imagen oficial de httpd](https://hub.docker.com/_/httpd)
- [Flask](https://flask.palletsprojects.com) y [Gunicorn](https://gunicorn.org)
- [Repositorio de GitOps usado](https://github.com/leinadesp/portainer-gitops)
