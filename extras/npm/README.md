# Nginx Proxy Manager: publicar servicios con dominio y HTTPS
<!-- etiquetas: Nginx Proxy Manager, proxy inverso, Let's Encrypt, HTTP-01, DNS-01, Access Lists -->

Nginx Proxy Manager (npm) es un proxy inverso con interfaz web. Recibe todas las peticiones por el 80 y el 443, mira el dominio y las reenvía al contenedor que toca, con su certificado. Se usa en la P12, la P14 y el PI-1.

## Publicar un servicio
1. **DNS:** un registro A del subdominio hacia la IP del servidor. Se espera a que resuelva con `nslookup`.
2. **Contenedor:** unido a la red `proxy` y **sin publicar puertos**.
3. **Proxy Host:** *Hosts → Proxy Hosts → Add Proxy Host*, con el dominio, el esquema `http`, el nombre del contenedor y su puerto **interno**.
4. **SSL:** *Request a new Certificate*, con *Force SSL* y *HTTP/2 Support*.
5. **Prueba:** abrirlo por `https://` y ver el candado.

![Pestaña SSL de un Proxy Host](img/pestana-ssl.png "La pestaña SSL: pide el certificado y obliga a usar HTTPS.")

## Qué hay en cada sección
| Sección | Para qué sirve |
|---|---|
| Proxy Hosts | Publica un servicio: dominio → contenedor y puerto |
| Redirection Hosts | Lleva un dominio a otra dirección |
| Streams | Reenvía TCP o UDP que no es web, como una base de datos |
| 404 Hosts | Página de error para dominios que apuntan al servidor y no tienen host |
| Access Lists | Protege un host con usuario y contraseña o por IP |
| Certificates | Dominios, caducidad y renovación |

## Un certificado por host o un comodín
| | Uno por host | Comodín (`*.dominio`) |
|---|---|---|
| Reto | HTTP-01: Let's Encrypt entra por el puerto 80 | DNS-01: lee un registro TXT del dominio |
| Necesita | El 80 abierto y el dominio resuelto | Que el proveedor del DNS tenga API y npm la soporte |
| Servicio nuevo | Pide su propio certificado | Reutiliza el que ya hay |
| Si se filtra la clave | Afecta a ese servicio | Afecta a todos los subdominios |

- El comodín **no cubre el dominio raíz**: se añade aparte.
- Nominalia no está entre los proveedores de npm. Lo más sencillo es llevar el DNS a uno que sí lo esté, como Cloudflare, y dejar el dominio registrado donde estaba.

## Seguridad y mantenimiento
- **El puerto 81 se cierra** en cuanto el panel tiene su propio dominio con HTTPS.
- *Block Common Exploits* activado en cada host.
- Si un servicio no debe ser público, se le asigna una **Access List**.
- **Copia:** las carpetas `data` y `letsencrypt`. **Actualizar**, después de la copia:

```bash
cd /stacks/npm && docker compose pull && docker compose up -d
docker logs npm            # qué está haciendo
```

## Problemas y soluciones
| Problema | Causa | Solución |
|---|---|---|
| Error 502 | Nombre o puerto interno mal escritos, o el contenedor no está en la red | `docker network inspect proxy` y corregir el host |
| No se emite el certificado | El dominio aún no resuelve o el 80 está cerrado | Comprobar con `nslookup` y revisar el cortafuegos |
| La web carga a medias | La aplicación usa WebSockets | Activar *Websockets Support* en el host |

## Preguntas que pueden salir
| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué se pone el nombre del contenedor y no una IP? | Docker resuelve los nombres dentro de la red. La IP puede cambiar al recrear el contenedor. |
| ¿Por qué el puerto interno y no el publicado? | npm llega por la red de Docker, sin pasar por los puertos del servidor. |
| ¿Cuándo hace falta el reto DNS-01? | Para un certificado comodín, o si el servidor no es accesible por el puerto 80. |
