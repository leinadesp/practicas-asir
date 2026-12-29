# Termius: dar de alta a un usuario con llave
<!-- etiquetas: Termius, SSH, ED25519, chage, authorized_keys, GitHub Education -->

Cómo se le da acceso SSH a una persona nueva sin que nadie más llegue a conocer su clave privada. El administrador solo crea la cuenta; las llaves las genera el propio usuario en su equipo con Termius, un cliente SSH con interfaz gráfica. Completa la P1 y la P4.

## Quién hace cada cosa
```mermaid
sequenceDiagram
    participant A as Administrador
    participant S as Servidor
    participant U as Usuario nuevo
    A->>S: adduser y chage -d 0
    A-->>U: usuario, IP y contraseña temporal (por canales distintos)
    U->>S: primer acceso con la contraseña temporal
    S-->>U: obliga a cambiarla y cierra la conexión
    Note over U: Genera su par de llaves en Termius
    U->>S: sube solo la llave pública
    U->>S: entra con su llave
```

Que las llaves las genere el usuario tiene un motivo: la privada solo existe en su equipo. Si en los registros aparece un acceso con esa llave, ha sido él.

## Lo que hace el administrador
```bash
su -                       # shell de login de root: carga el PATH con /usr/sbin
adduser usuario
chage -d 0 usuario         # la contraseña caduca ya: tendrá que cambiarla al entrar
chage -l usuario           # comprobarlo
systemctl status ssh
```

![Salida de chage -l](img/contrasena-caducada.png "Con chage -d 0, la contraseña queda marcada para cambiarla en el próximo acceso.")

El usuario y la contraseña temporal se entregan por dos canales distintos. Así, quien intercepte uno no tiene el acceso completo.

## Lo que hace el usuario
1. **Primer acceso** con `ssh usuario@IP_DEL_SERVIDOR`: acepta la huella del servidor y cambia la contraseña. La conexión se cierra.
2. **Prepara `~/.ssh`** en el servidor. Lo hace él mismo para que los archivos nazcan con él como propietario.
3. **Crea el host** en Termius: *Vaults → Hosts → New Host*, con la IP y su usuario.
4. **Genera la llave**: *Keychain → New key → Generate key*.
5. **La sube** con *Export to host*, que la añade a `~/.ssh/authorized_keys`.
6. **Cambia el host** para que use la llave en lugar de la contraseña.

![Ficha del host en Termius con la llave elegida](img/host-con-llave.png "El paso 6: sin contraseña y con la llave elegida.")

```bash
mkdir -p ~/.ssh && chmod 700 ~/.ssh
touch ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys
```

Con permisos más abiertos, SSH rechaza la llave (opción `StrictModes`, activa por defecto).

| Opción de la llave | Valor | Por qué |
|---|---|---|
| Key type | ED25519 | Moderno, rápido y con claves cortas |
| Passphrase | Una frase de paso | Cifra la privada: si roban el archivo, no sirve sin ella |
| Cipher | AES-256 | Con qué se cifra la privada |
| Rounds | 100 | Más rondas hacen más lento un ataque de fuerza bruta |

![Formulario Generate Key de Termius](img/generar-llave.png "El formulario de Termius con esos valores.")

El equivalente en la terminal:

```bash
ssh-keygen -t ed25519 -a 100 -C "usuario-servidor" -f ~/.ssh/usuario_servidor
```

## Qué plan de Termius hace falta
Con el gratuito, **Starter**, se puede hacer todo lo anterior. **Pro** añade sobre todo la sincronización de hosts y llaves entre varios equipos.

Los estudiantes pueden pedir Pro gratis a través de **GitHub Education**:

1. Activar la verificación en dos pasos en GitHub. Sin ella, el envío falla.
2. Enviar la solicitud en *Settings → Education benefits*, con un justificante de matrícula con fecha y membrete del centro.
3. Esperar a que el estado pase a **Activated**. Con *Approved* todavía no funcionan las ofertas, y el cambio puede tardar unos días.
4. Vincular la cuenta de GitHub en `termius.com/education`.

## Problemas y soluciones
| Problema | Causa | Solución |
|---|---|---|
| `adduser: orden no encontrada` siendo root | `su root`, sin guion, conserva el `PATH` del usuario anterior | Entrar con `su -` o llamar a `/usr/sbin/adduser` |
| Termius muestra una huella distinta a la de Windows | El servidor tiene varias claves de host y cada cliente negocia la que prefiere (ED25519 o ECDSA) | Comprobar en el servidor que las dos son suyas |
| GitHub no deja crear la solicitud | La cuenta no tenía la verificación en dos pasos | Activarla y repetir el envío |
| GitHub propone otro centro o exige un correo del centro | Asocia el dominio del correo a otra entrada de su lista | Buscar el centro por su nombre y probar con la otra entrada |

## Preguntas que pueden salir
| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué genera las llaves el usuario y no el administrador? | Para que la privada solo exista en su equipo. Si la creara el administrador, la conocerían dos personas. |
| ¿Qué hace `chage -d 0`? | Marca la contraseña como caducada, así que el sistema obliga a cambiarla en el primer inicio de sesión. |
| ¿Qué diferencia hay entre `su` y `su -`? | `su -` abre una shell de login y carga el entorno de root, con su `PATH`. `su` a secas conserva el del usuario anterior. |
| ¿Termius es más seguro que `ssh`? | No cambia el protocolo: por debajo es una conexión SSH normal. Añade organización y un almacén cifrado. |
