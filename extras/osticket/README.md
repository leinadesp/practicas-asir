# osTicket: el recorrido de una incidencia
<!-- etiquetas: osTicket, soporte, tickets, SLA, MariaDB -->

osTicket es un sistema de soporte: cada incidencia es un ticket con su estado, su responsable y su historial. Se usa en la P12.

## Quién entra y por dónde
| Quién | Dónde | Qué hace |
|---|---|---|
| Cliente | `/open.php` | Abre un ticket y consulta cómo va |
| Agente | `/scp` | Ve los tickets de su departamento, los responde y los cierra |
| Administrador | *Admin Panel*, dentro de `/scp` | Configura departamentos, roles, temas y correo |

## El recorrido
```mermaid
sequenceDiagram
    participant C as Cliente
    participant O as osTicket
    participant A as Agente
    C->>O: abre el ticket
    O-->>A: aparece en la cola Open
    A->>O: responde y elige el estado Closed
    O-->>C: aviso por correo (si está configurado)
    Note over O: Queda el historial en la cola Closed
```

- **Post Reply** es la respuesta que ve el cliente; **Post Internal Note** es una nota solo para los agentes.
- En la práctica se probó abrir, ver, responder y cerrar. Los avisos no, porque el correo no está configurado.

## Lo primero que se configura
1. **La contraseña de `ostadmin`**: viene una por defecto y se cambia en el primer acceso.
2. **Departamentos y roles**: quién atiende y qué puede hacer.
3. **Temas de ayuda**: lo que elige el cliente al abrir el ticket, y a qué departamento va.
4. **Planes de SLA**: cuánto tiempo hay para resolver cada tipo de incidencia.
5. **Correo** de entrada y salida.

## La raíz, al panel de agentes
En la pestaña *Advanced* de su host en npm. El portal de clientes sigue en `/open.php`.

```nginx
location = / {
    return 301 https://$host/scp/;
}
```

## Copias de seguridad
- La **base de datos**, mejor con un volcado (`mysqldump`) que copiando la carpeta.
- Las carpetas `config` y `data`.
- El `.env`, aparte: contiene las contraseñas (permisos 600).

## Preguntas que pueden salir
| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué en el origen del ticket sale una IP interna de Docker? | Las peticiones llegan a través de npm, así que osTicket ve al proxy y no al cliente. |
| ¿Qué es un SLA? | El plazo acordado para resolver una incidencia. osTicket calcula con él la fecha de vencimiento. |
| ¿Por qué la base de datos no está en la red del proxy? | Solo la necesita osTicket. En su propia red, ni npm ni los demás servicios llegan a ella. |
