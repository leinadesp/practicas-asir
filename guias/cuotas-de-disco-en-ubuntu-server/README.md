# Cuotas de disco en Ubuntu Server
<!-- etiquetas: Ubuntu Server, cuotas, ext4, fstab, edquota, repquota -->
<!-- fecha: 2026-02-17 -->

## Objetivo
Limitar cuánto espacio y cuántos archivos puede usar cada usuario o cada grupo en un sistema de archivos, y comprobar qué pasa al llegar al límite.

## Cómo funciona
Se puede limitar el **espacio** (bloques de 1 KB) o el **número de archivos** (i-nodos). Y cada límite puede ser de dos tipos:

| Límite | Qué pasa al superarlo |
|---|---|
| **Duro** (*hard*) | No se puede pasar nunca: la escritura falla |
| **Blando** (*soft*) | Se permite durante el **periodo de gracia**. Si se agota, funciona como duro |

```mermaid
flowchart TD
    A["El usuario escribe"] --> B{"¿Supera el blando?"}
    B -- no --> OK["Se escribe"]
    B -- sí --> C{"¿Supera el duro?"}
    C -- sí --> NO["Disk quota exceeded"]
    C -- no --> D{"¿Queda periodo<br/>de gracia?"}
    D -- sí --> OK
    D -- no --> NO
```

## Qué hice
1. Añadí un disco de 1 GB, lo formateé en ext4 y lo monté de forma permanente en `/cuotas`, con las opciones de cuotas.
2. Creé tres usuarios y los metí en un grupo.
3. Puse a los tres una **cuota dura** de 11 MB y la llené con `dd` hasta que dejó de escribir.
4. A uno le puse una **blanda** de 9 MB con un día de gracia. Después adelanté el reloj para ver qué pasa cuando se agota.
5. A otro, que ya ocupaba 7 MB, le **bajé el límite** a 5 MB.
6. Probé una cuota de **grupo** (blanda, 16 MB) y otra por **número de archivos** (10 blanda y 15 dura).

## Comandos y configuración clave
La línea de `/etc/fstab`, con las dos opciones de cuotas:

```text
UUID=...   /cuotas   ext4   defaults,usrquota,grpquota   0   2
```

```bash
sudo apt install quota
sudo mount -a && mount | grep /cuotas      # tienen que salir usrquota y grpquota
sudo quotacheck -vugc /cuotas              # crea los ficheros de cuotas
sudo quotaon -vug /cuotas                  # activarlas
```

| Comando | Para qué |
|---|---|
| `edquota -u usuario` | Editar los límites de un usuario |
| `edquota -g grupo` | Editar los de un grupo |
| `edquota -t` | Periodo de gracia general |
| `edquota -T -u usuario` | Tiempo de gracia de un usuario concreto |
| `repquota -s /cuotas` | Informe de todos los usuarios (`-g`, de los grupos) |
| `quota -u usuario` | El estado de uno solo |
| `quotaoff -vug` y `quotaon -vug` | Desactivar y activar, para aplicar cambios |

Llenar la cuota de golpe para probarla:

```bash
for ((i=0;i<11;i++)); do dd if=/dev/zero of=/cuotas/arch$i bs=1k count=1024; done
```

## Leer el informe
Los dos signos junto al usuario son la clave: el primero es el **espacio** y el segundo, los **archivos**. Un `+` significa que ha pasado el límite blando.

![Informe de repquota con +- en un usuario](img/cuota-blanda.png "El +- indica que ha superado el límite blando de espacio. Le quedan 6 días de gracia.")

![Informe de repquota con -+ en un usuario](img/repquota-archivos.png "Aquí es -+: el límite superado es el de archivos (15, con 10 de blando).")

## Problemas y soluciones
| Problema | Causa | Solución |
|---|---|---|
| Los cambios no se aplican | Las cuotas estaban activas mientras se modificaban | `quotaoff` y `quotaon` |
| `quotacheck` avisa de que puede dañar el archivo de cuotas | Las cuotas están activas | Desactivarlas antes de comprobar |
| El reloj vuelve a su hora al adelantarlo | La máquina lo sincroniza por red o con el anfitrión | Desconectar la red de la máquina antes de cambiarlo |
| No sale el periodo de gracia | Solo aparece cuando se supera el límite blando | Superarlo |

## Cómo lo comprobé
- Con la cuota dura llena, escribir una línea más da `Disk quota exceeded`.
- Con la blanda superada se puede seguir escribiendo; al adelantar el reloj más allá de la gracia, ya no.
- Al bajar el límite por debajo de lo ocupado, los archivos **no se borran**, pero el usuario no puede escribir más.

![touch falla a partir del archivo 16](img/limite-de-archivos.png "Con un límite duro de 15 archivos, el 16 ya no se crea aunque esté vacío.")

## Resultado
Un volumen donde cada usuario tiene su límite, y un informe que dice quién lo ha pasado y cuánto tiempo le queda.

## Lo aprendido
- La cuota blanda avisa y da margen; la dura corta.
- Limitar i-nodos evita que alguien llene el disco de archivos vacíos, que casi no ocupan.
- Las cuotas van por sistema de archivos, no por carpeta. En XFS sí se puede limitar un directorio (se llama *proyecto*).

## Preguntas que pueden salir
| Pregunta | Respuesta corta |
|---|---|
| ¿Qué diferencia hay entre límite duro y blando? | El duro no se puede superar. El blando sí, durante el periodo de gracia. |
| ¿Qué pasa cuando se acaba el periodo de gracia? | El límite blando pasa a funcionar como duro: no se puede escribir hasta bajar de él. |
| ¿Qué es un i-nodo? | La estructura que guarda las características de un archivo o directorio. Limitarlos limita cuántos se pueden crear. |
| ¿Qué significa `+-` en `repquota`? | Que se ha superado el límite blando de espacio, pero no el de archivos. |
| ¿Qué ocurre si se baja la cuota por debajo de lo que ya ocupa? | No se borra nada, pero el usuario no puede escribir más. |
