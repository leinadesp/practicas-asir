# LVM en Ubuntu con NTFS y ampliación del volumen
<!-- etiquetas: LVM, volumen lógico, NTFS, ntfs-3g, ntfsresize, Ubuntu Desktop 24.04, Administración de discos, Proxmox -->
<!-- fecha: 2026-02-08 18:20 -->

## Objetivo
Juntar dos discos en un único volumen con **LVM** (el gestor de volúmenes lógicos de Linux), formatearlo en NTFS, montarlo de forma permanente y comprobar que se puede **ampliar** añadiendo un tercer disco sin perder los datos.

## Cómo funciona
LVM no trabaja directamente con los discos, sino con tres capas:

- **Volumen físico (PV):** un disco (o partición) preparado para LVM.
- **Grupo de volúmenes (VG):** una bolsa de espacio formada por uno o varios volúmenes físicos.
- **Volumen lógico (LV):** un trozo del grupo, que el sistema ve como un disco y en el que se crea el sistema de ficheros.

Aquí el volumen lógico ocupa **todo** el grupo, así que une el espacio de los discos en uno solo (un volumen *lineal* o «distribuido»: primero se llena un disco y luego el siguiente). La ventaja es poder crecer: se añade un disco al grupo, se estira el volumen y se agranda el sistema de ficheros.

```mermaid
flowchart LR
    D1["Disco 1<br/>6 GB"] --> VG
    D2["Disco 2<br/>6 GB"] --> VG
    D3["Disco 3 (se añade después)<br/>6 GB"] -.-> VG
    VG["Grupo de volúmenes<br/>12 GB → 18 GB"] --> LV["Volumen lógico<br/>todo el grupo"]
    LV --> FS["NTFS montado en /datos"]
```

- **No es un RAID:** este volumen suma capacidad pero **no tiene redundancia**. Si falla uno de los discos, se pierde el volumen entero (los datos están repartidos entre ellos). Para tolerar fallos hace falta un RAID (ver la guía del RAID 5 con `mdadm`).
- **Crecer es fácil:** añadir un disco al grupo y estirar el volumen es rápido; reducir es mucho más delicado.

## Qué hice
Trabajé en una máquina virtual con Ubuntu Desktop 24.04 en un servidor Proxmox: un disco del sistema de 100 GB y, para la práctica, dos discos nuevos de 6 GB (`sdb` y `sdc`). Más adelante añadí un tercero (`sdd`).

1. Añadí los dos discos de 6 GB a la máquina desde Proxmox (pestaña Hardware) y comprobé con GParted y con `lsblk` que aparecían vacíos.
2. Probé `pvcreate` y falló: no estaba instalado LVM. Actualicé los paquetes e instalé `lvm2` y `ntfs-3g` (este último para poder crear y usar NTFS en Linux).
3. Creé los dos volúmenes físicos, el grupo de volúmenes y un volumen lógico que ocupa todo el espacio.
4. Formateé el volumen en NTFS con un formateo rápido y lo monté en una carpeta nueva.
5. Añadí una línea a `/etc/fstab` para que se monte en cada arranque.
6. Revisé cada capa con las órdenes `pvdisplay`, `vgdisplay` y `lvdisplay` (y sus versiones `scan`) y comprobé el tamaño con `df -h`.
7. Copié una imagen al volumen (con `sudo`) y la vi desde el explorador de archivos.
8. **Ampliación:** añadí un tercer disco de 6 GB desde Proxmox, lo convertí en volumen físico, lo metí en el grupo y estiré el volumen lógico hasta ocupar todo.
9. El sistema de ficheros NTFS no crece solo: hubo que desmontarlo y ejecutar `ntfsresize`. Después lo volví a montar y comprobé que el tamaño pasaba de 12 GB a 18 GB y que la imagen seguía ahí.

## Comandos y configuración clave
### Preparación e instalación
```bash
lsblk                                   # discos nuevos: sdb y sdc (6 GB)
sudo pvcreate /dev/sdb /dev/sdc         # falla: «orden no encontrada» (falta lvm2)
sudo apt update
sudo apt install lvm2 ntfs-3g -y
```

### Crear las tres capas
```bash
sudo pvcreate /dev/sdb /dev/sdc                         # volúmenes físicos
sudo vgcreate gr_datos /dev/sdb /dev/sdc                # grupo de volúmenes
sudo lvcreate -l 100%FREE -n lvol_datos gr_datos        # volumen lógico con todo el espacio
```

- **pvcreate:** marca los discos como volúmenes físicos (borra lo que tuvieran).
- **vgcreate nombre discos:** crea el grupo con los volúmenes físicos indicados.
- **-l 100%FREE:** usa todo el espacio libre del grupo (`-L 5G` pediría un tamaño fijo).
- **-n:** nombre del volumen lógico. Queda en `/dev/gr_datos/lvol_datos`.

### Formatear y montar
```bash
sudo mkfs.ntfs -Q /dev/gr_datos/lvol_datos      # NTFS con formateo rápido
sudo mkdir -p /datos
sudo mount /dev/gr_datos/lvol_datos /datos
```

- **-Q:** formateo rápido (no escribe ceros en todo el volumen); el tamaño de clúster se pone solo en 4096 bytes.
- **Se necesita `ntfs-3g`:** es el controlador que permite crear y escribir en NTFS desde Linux.

### Montaje permanente
```bash
sudo nano /etc/fstab
```

Línea añadida al final:

```
/dev/mapper/gr_datos-lvol_datos  /datos  ntfs-3g  defaults  0  0
```

- **/dev/mapper/VG-LV:** el nombre estable del volumen lógico (grupo y volumen unidos por un guion). Al contrario que `sdb` o `sdc`, no depende de la letra del disco.
- **ntfs-3g:** el tipo de sistema de ficheros.
- **0 0:** sin copia con `dump` y sin revisión de disco al arrancar (NTFS no se revisa con `fsck`).

### Comprobar cada capa
```bash
sudo pvdisplay ; sudo pvscan     # volúmenes físicos
sudo vgdisplay ; sudo vgscan     # grupo de volúmenes
sudo lvdisplay ; sudo lvscan     # volumen lógico
df -h /datos                     # tamaño del sistema de ficheros
```

| Orden | Qué enseña | Valores en la práctica |
|---|---|---|
| `pvdisplay` | Cada disco, a qué grupo pertenece y su espacio | 6 GiB por disco, 1535 extensiones de 4 MiB cada uno, sin espacio libre |
| `vgdisplay` | El grupo: tamaño, número de discos y volúmenes | 11,99 GiB, 2 volúmenes físicos, 1 volumen lógico, 3070 extensiones |
| `lvdisplay` | El volumen lógico: ruta, tamaño y segmentos | 11,99 GiB y **2 segmentos** (uno por disco); `ACTIVE` en `lvscan` |
| `df -h` | El sistema de ficheros montado | 12 GB, con un 1 % usado |

Una **extensión** (PE) es el trozo mínimo en que LVM reparte el espacio: 4 MiB por defecto. Un volumen lógico se forma con extensiones, y por eso `lvdisplay` cuenta «segmentos».

### Copiar datos al volumen
```bash
cd ~/Descargas
sudo cp imagen.jpeg /datos/      # el volumen es de root: hace falta sudo
```

### Ampliar con un tercer disco
```bash
lsblk                                        # aparece el disco nuevo: sdd
sudo pvcreate /dev/sdd                       # nuevo volumen físico
sudo vgextend gr_datos /dev/sdd              # lo añade al grupo
sudo lvextend -l +100%FREE /dev/gr_datos/lvol_datos   # estira el volumen con el espacio nuevo
sudo umount /datos                           # el NTFS hay que desmontarlo antes de agrandarlo
sudo ntfsresize -f /dev/gr_datos/lvol_datos  # agranda el sistema de ficheros al tamaño del volumen
sudo mount -a                                # vuelve a montar todo lo de /etc/fstab
```

- **vgextend:** añade un volumen físico a un grupo que ya existe.
- **-l +100%FREE:** suma al volumen todo el espacio libre del grupo (el `+` indica que se añade a lo que ya tiene).
- **Estirar el volumen no basta:** el sistema de ficheros sigue ocupando el tamaño antiguo hasta que se agranda también. Con `ext4` se haría con `resize2fs`; con NTFS, con `ntfsresize`.
- **ntfsresize sin `--size`:** agranda el sistema de ficheros hasta ocupar todo el dispositivo. Lo hizo de unos 12 877 MB a 19 315 MB.
- **-f:** lo fuerza aunque el sistema de ficheros esté marcado para revisión. `ntfsresize` siempre deja programada una comprobación de consistencia que Windows haría en su primer arranque.
- **mount -a:** monta todo lo de `fstab` que no esté montado, y así recupera `/datos`.

Comprobación final: `pvscan` enseña tres volúmenes físicos con 17,99 GiB en total, `vgdisplay` tiene 3 volúmenes físicos y 4605 extensiones, `lvdisplay` pasa a **3 segmentos** y `df -h /datos` indica 18 GB con la imagen intacta.

## Problemas y soluciones
- **`pvcreate: orden no encontrada`:** LVM no venía instalado. Se resuelve con `sudo apt install lvm2` (y `ntfs-3g` para NTFS).
- **`ntfsresize` dio «mounted read-write»:** el volumen estaba montado. Hay que desmontarlo antes (`umount`), agrandarlo y montarlo de nuevo.
- **Tras estirar el volumen, `df` seguía enseñando 12 GB:** `lvextend` solo agranda el volumen lógico; el sistema de ficheros se agranda aparte con `ntfsresize`.
- **«Permiso denegado» al copiar:** el volumen recién formateado es de root. Se copió con `sudo`.
- **No hay `fsck` para NTFS en `fstab`:** por eso el último número de la línea es 0.

## Cómo lo comprobé
- **Antes de crearlo:** GParted y `lsblk` enseñaron dos discos de 6 GB sin particiones.
- **Después de crearlo:** `lsblk` mostró los dos discos con el volumen lógico de 12 GB montado en `/datos`, y `df -h` indicó 12 GB.
- **Cada capa:** `pvscan`, `vgscan` y `lvscan` encontraron los discos, el grupo (`lvm2`) y el volumen (`ACTIVE`).
- **Datos:** la imagen copiada se veía en el explorador de archivos, dentro de `/datos`.
- **Tras ampliar:** `lsblk` mostró el tercer disco dentro del grupo, `pvscan` sumó 17,99 GiB, `df -h` indicó 18 GB y la imagen seguía en su sitio.

![Salida de ntfsresize](img/ntfsresize.png "El último paso al ampliar: desmontar, crecer el sistema de archivos y volver a montar.")

## Resultado
Un volumen NTFS de 12 GB hecho con dos discos, montado de forma permanente en `/datos`, que se amplió a 18 GB añadiendo un tercer disco, sin perder ningún dato y sin reformatear.

## Lo aprendido
- LVM funciona por capas: volúmenes físicos, grupo de volúmenes y volumen lógico.
- Ampliar es sencillo: `pvcreate`, `vgextend`, `lvextend` y agrandar el sistema de ficheros (`resize2fs` en ext4, `ntfsresize` en NTFS).
- Este volumen suma capacidad pero **no protege contra fallos**: si un disco falla, se pierde todo. No sustituye a un RAID ni a una copia de seguridad.
- En `fstab` conviene usar el nombre `/dev/mapper/...` (o el UUID) y no las letras de los discos.
- Para NTFS en Linux hace falta `ntfs-3g`, y el sistema de ficheros ha de estar desmontado para agrandarlo.

## Preguntas que pueden salir
- **¿Qué es LVM?** El gestor de volúmenes lógicos de Linux: permite agrupar discos y repartir el espacio en volúmenes que se pueden ampliar.
- **¿Cuáles son las tres capas de LVM?** Volumen físico (PV), grupo de volúmenes (VG) y volumen lógico (LV).
- **¿Cómo se crea un volumen con dos discos?** `pvcreate` en cada disco, `vgcreate` con los dos y `lvcreate -l 100%FREE -n nombre grupo`.
- **¿Qué significa `-l 100%FREE`?** Que el volumen usa todo el espacio libre del grupo.
- **¿Es lo mismo LVM que un RAID?** No. Este volumen suma capacidad pero no tiene redundancia: si falla un disco, se pierde todo.
- **¿Cómo se amplía un volumen?** Se prepara el disco nuevo con `pvcreate`, se añade con `vgextend`, se estira el volumen con `lvextend` y se agranda el sistema de ficheros.
- **¿Por qué hace falta `ntfsresize` después de `lvextend`?** Porque `lvextend` solo agranda el volumen; el sistema de ficheros no crece hasta que se le ordena.
- **¿Por qué hubo que desmontar antes de `ntfsresize`?** Porque agranda un sistema de ficheros NTFS que no puede estar montado.
- **¿Qué es una extensión (PE)?** El trozo mínimo en que LVM reparte el espacio: 4 MiB por defecto.
- **¿Para qué sirve `ntfs-3g`?** Para crear, leer y escribir NTFS en Linux.
- **¿Qué muestra `lvdisplay` en «Segments»?** Cuántos trozos (uno por disco, aquí) forman el volumen: 2 antes de ampliar y 3 después.
- **¿Por qué se usa `/dev/mapper/...` en `fstab`?** Es el nombre estable del volumen lógico y no depende de la letra del disco.

## Fuentes
- [Red Hat: configurar y gestionar volúmenes lógicos (LVM)](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/configuring_and_managing_logical_volumes/managing-lvm-physical-volumes)
- [Debian: `ntfsresize(8)`](https://manpages.debian.org/trixie/ntfs-3g/ntfsresize.8.en.html)
