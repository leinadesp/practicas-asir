# Discos básicos en Windows 10 y en Ubuntu con GParted
<!-- etiquetas: Windows 10, Administración de discos, Ubuntu Desktop, GParted, fstab, ext4, NTFS -->
<!-- fecha: 2026-02-04 10:00 -->

## Objetivo
Hacer los mismos cambios de particiones en Windows y en Linux, y ver qué permite cada uno: crear, eliminar, reducir y extender hasta que no quede espacio sin usar.

## Cómo funciona
Una partición solo puede crecer sobre el espacio libre que tiene **justo al lado**. Cuando el hueco está en otro sitio, cada sistema lo resuelve a su manera:

| | Windows (Administración de discos) | Linux (GParted) |
|---|---|---|
| Hueco no contiguo | Convierte el disco en **dinámico** y reparte el volumen en trozos | **Mueve** las particiones para juntar el hueco |
| Cuándo se aplica | Al momento | Se acumulan las operaciones y se aplican juntas |
| Dónde se monta | Asigna una letra | Se indica en `/etc/fstab` |

## Qué hice
**En Windows 10**, con un disco nuevo de 3 GB:

1. Creé tres particiones: 256 MB, 512 MB y el resto.
2. Eliminé la primera y reduje la tercera en 512 MB.
3. Extendí la segunda para ocupar los dos huecos. Al no estar juntos, el disco pasó a dinámico.
4. Intenté extender la del sistema sobre el 10 % que había añadido a su disco. **No se puede.**

**En Ubuntu Desktop**, con otro disco igual y GParted:

1. Creé las mismas tres particiones en NTFS.
2. Eliminé la tercera, reduje la segunda en 100 MB y extendí la primera.
3. Formateé las dos en **ext4** y las monté de forma permanente en `/mnt/part1` y `/mnt/part2`.

## Comandos y configuración clave
```bash
sudo blkid /dev/sdb1 /dev/sdb2         # los UUID para fstab
sudo mkdir -p /mnt/part1 /mnt/part2
sudo systemctl daemon-reload
sudo mount -a                          # monta lo de fstab sin reiniciar
df -h                                  # comprobar tamaño y punto de montaje
```

```text
UUID=...   /mnt/part1   ext4   defaults   0   2
UUID=...   /mnt/part2   ext4   defaults   0   2
```

## Problemas y soluciones
| Problema | Causa | Solución |
|---|---|---|
| *Extender volumen* sale desactivado en la partición del sistema | Entre ella y el espacio libre hay otra partición (la de recuperación) | En un disco básico hace falta que el hueco esté al lado: habría que quitar o mover la de en medio |
| Windows quiere convertir el disco en dinámico | Los huecos no son contiguos | Aceptarlo en un disco de datos |

![Menú con Extender volumen desactivado](img/extender-desactivado.png "La partición del sistema no se puede extender: el espacio libre no está a su lado.")

## Cómo lo comprobé
![Disco dinámico con Par2 en tres trozos](img/particion-repartida.png "En Windows, el volumen Par2 queda repartido en tres trozos del disco.")

![GParted con las dos particiones finales](img/gparted.png "En GParted no quedan huecos: las particiones se han movido.")

![Salida de df -h](img/montadas.png "Las dos particiones, montadas desde fstab.")

## Resultado
Los dos discos quedan ocupados por completo: en Windows, con un volumen repartido en un disco dinámico; en Linux, con dos particiones normales.

## Lo aprendido
- El orden de las particiones importa tanto como su tamaño.
- `mount -a` prueba el `fstab` sin reiniciar. Un error ahí puede impedir que la máquina arranque.
- Conviene usar el UUID y no `/dev/sdb1`: la letra puede cambiar al añadir o quitar discos.

## Preguntas que pueden salir
| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué no se podía extender la partición del sistema en Windows 10? | El espacio libre no estaba junto a ella: había otra partición en medio. |
| ¿Cómo consigue GParted lo que Windows no puede en un disco básico? | Mueve las particiones para que el hueco quede al lado de la que se quiere extender. |
| ¿Para qué sirve `mount -a`? | Monta todo lo que hay en `/etc/fstab`, y así se comprueba sin reiniciar. |
| ¿Por qué usar el UUID en `fstab`? | Identifica la partición siempre. El nombre del dispositivo depende del orden en que se detectan los discos. |
