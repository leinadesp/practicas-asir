# Uptime Kuma: vigilar servicios y recibir avisos
<!-- etiquetas: Uptime Kuma, monitorización, SQLite, WebSocket, notificaciones -->

Uptime Kuma comprueba cada cierto tiempo que un servicio responde, guarda el historial y avisa cuando se cae. Se usa en la P10 y la P12.

## Primer acceso
1. Un asistente pregunta qué **base de datos** usar. SQLite basta para una instalación pequeña.
2. Después se crea la cuenta de administrador.

Detrás de npm hay que activar **Websockets Support**: la interfaz funciona por WebSocket y sin eso no carga bien.

## Añadir un monitor
| Campo | Para qué sirve |
|---|---|
| Tipo | Qué se comprueba: HTTP(s), puerto TCP, ping, DNS, palabra clave… |
| Intervalo | Cada cuántos segundos (60 por defecto) |
| Reintentos | Fallos seguidos antes de darlo por caído y avisar |
| Tiempo de espera | Cuánto se espera la respuesta |
| Notificaciones | A qué canales avisa: correo, Telegram, Discord… |
| Expiración | Avisa antes de que caduque el certificado o el dominio |

Cada ficha muestra la respuesta actual y la media, el porcentaje de tiempo activo y los eventos. Lo más útil es un monitor por cada servicio publicado, incluido el propio npm.

## Otras opciones
- **Páginas de estado:** una página pública con los monitores que elijas.
- **Mantenimiento:** una ventana en la que no avisa, para las actualizaciones.
- **Probar siempre el aviso** con su botón de prueba: un canal mal configurado no se nota hasta que hace falta.

## Mantenimiento
```bash
docker exec -it ukuma npm run reset-password     # contraseña olvidada, sin perder monitores
cd /stacks/ukuma && docker compose stop          # parar antes de copiar la carpeta data
docker compose pull && docker compose up -d      # actualizar, después de la copia
```

La carpeta de datos tiene que estar en un **disco local**: las unidades de red no son compatibles con su base de datos.

## Problemas y soluciones
| Problema | Causa | Solución |
|---|---|---|
| El formulario de administrador no responde | El asistente de la base de datos no ha terminado | Abrir la raíz del sitio, no `/setup`, y elegir la base de datos |
| La página se queda cargando tras el proxy | Faltan los WebSockets | Activar *Websockets Support* en npm |

## Preguntas que pueden salir
| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué no basta con vigilar desde el mismo servidor? | Si se cae el servidor entero, cae también el vigilante y nadie avisa. Hace falta uno externo. |
| ¿Para qué sirven los reintentos? | Evitan avisos por un fallo puntual: solo avisa si falla varias veces seguidas. |
| ¿Por qué se para el contenedor antes de copiar los datos? | Para que los ficheros de la base de datos queden coherentes. |
