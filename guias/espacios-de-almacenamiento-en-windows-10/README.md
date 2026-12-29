# Espacios de almacenamiento en Windows 10: un RAID 1 que se repara
<!-- etiquetas: Windows 10, Espacios de almacenamiento, RAID 1, Reflejo doble, VirtualBox -->
<!-- fecha: 2026-02-04 18:00 -->

## Objetivo
Crear el equivalente a un RAID 1 con los Espacios de almacenamiento de Windows 10, romperlo quitando un disco y recuperarlo sin perder los datos.

## Cómo funciona
Los discos se juntan en un **grupo de almacenamiento**, y dentro del grupo se crean **espacios**, que son las unidades que ve Windows. La protección se elige al crear el espacio:

| Tipo de resistencia | Se parece a | Discos mínimos | Soporta perder |
|---|---|---|---|
| Simple | RAID 0 | 1 | Ninguno |
| **Reflejo doble** | RAID 1 | 2 | 1 disco |
| Reflejo triple | RAID 1 de tres copias | 5 | 2 discos |
| Paridad | RAID 5 | 3 | 1 disco |

```mermaid
flowchart LR
    D1["Disco 1<br/>6 GB"] --> G["Grupo de<br/>almacenamiento"]
    D2["Disco 2<br/>6 GB"] --> G
    G --> E["Espacio con reflejo doble<br/>unidad F:"]
```

## Qué hice
1. Añadí **dos discos** de 6 GB a la máquina.
2. En *Panel de control → Sistema y seguridad → Espacios de almacenamiento* creé un grupo con los dos y un espacio con **reflejo doble**.
3. Copié unas imágenes a la unidad nueva.
4. Con la máquina apagada, **quité uno de los discos** y volví a arrancar.
5. Añadí un **disco nuevo**, lo agregué al grupo y quité el que ya no estaba.

## Reparar el grupo
Con un disco menos, los datos siguen accesibles, pero sin protección:

![Grupo con advertencia: resistencia reducida](img/resistencia-reducida.png "Falta un disco: el espacio funciona, pero avisa de que la resistencia es reducida.")

1. *Cambiar configuración*, para poder tocar el grupo.
2. *Agregar unidades* y elegir el disco nuevo. Windows vuelve a hacer la segunda copia.
3. Cuando el disco perdido sale como *Listo para quitar*, *Quitar*.

![Grupo correcto con dos discos](img/reflejo-recuperado.png "Con el disco nuevo, todo vuelve a estar en Aceptar.")

## Problemas y soluciones
| Problema | Causa | Solución |
|---|---|---|
| El espacio útil es la mitad de lo esperado | El reflejo guarda dos copias de todo | Es lo normal: dos discos de 6 GB dan algo más de 5 GB |
| No deja quitar el disco que falta | Aún no se ha preparado su retirada | Agregar antes el nuevo y esperar a *Listo para quitar* |

## Cómo lo comprobé
- La unidad se abre con un solo disco, y con el nuevo después de reparar.
- Las imágenes siguen ahí en los dos casos.

## Resultado
Un volumen reflejado que ha sobrevivido a la pérdida de un disco y vuelve a tener sus dos copias.

## Lo aprendido
- Es más flexible que el reflejo del Administrador de discos: los discos se añaden y se quitan del grupo.
- Se agrega el disco nuevo **antes** de quitar el averiado.
- Un RAID no es una copia de seguridad: si borras un archivo, se borra en los dos discos.

## Preguntas que pueden salir
| Pregunta | Respuesta corta |
|---|---|
| ¿Qué es un grupo de almacenamiento? | Un conjunto de discos físicos del que se saca el espacio para crear unidades. |
| ¿A qué RAID equivale el reflejo doble? | A un RAID 1: dos copias de cada dato en discos distintos. |
| ¿Qué pasa al fallar un disco del reflejo? | Los datos siguen disponibles, con la resistencia reducida, hasta que se repone. |
| ¿Por qué no sustituye a las copias de seguridad? | Protege de que se rompa un disco, no de un borrado, un virus o un error. |
