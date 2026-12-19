# Arquitectura del laboratorio

## Equipos

| Equipo | Sistema / configuración | Función |
| --- | --- | --- |
| Kali Linux | Kali Linux | Máquina independiente para futuras auditorías |
| Windows 1 | Windows 10 22H2, Python y Flask | Ejecuta la aplicación web |
| Windows 2 | Windows 10 22H2 | Cliente que simula a un usuario final |

Las tres máquinas corren en Oracle VirtualBox.

## Direccionamiento IP

| Interfaz / equipo | Dirección | Máscara | Rol |
| --- | --- | --- | --- |
| G0/0/0 | 192.168.10.1 | /24 | Puerta de enlace LAN |
| G0/0/1 | 192.168.20.254 | /24 | Puerta de enlace WAN |
| Windows 1 | 192.168.10.10 | 255.255.255.0 | Servidor Flask |
| Windows 2 | 192.168.10.20 | 255.255.255.0 | Cliente |
| Kali Linux | 192.168.20.10 | 255.255.255.0 | Auditoría (futuro) |

## Segmentos

- **LAN `192.168.10.0/24`** (`RedSeguridad`): Windows 1 y Windows 2.
- **WAN `192.168.20.0/24`**: Kali Linux, aislado de los equipos Windows.

## Servicio expuesto

- Protocolo: HTTP
- Puerto: TCP **5000**
- Host: Windows 1 (`192.168.10.10`)

## Diagrama (Mermaid)

```mermaid
flowchart LR
    subgraph WAN["WAN 192.168.20.0/24"]
        K["Kali Linux<br/>192.168.20.10"]
    end
    subgraph LAN["LAN 192.168.10.0/24 (RedSeguridad)"]
        W1["Windows 1<br/>192.168.10.10<br/>Flask :5000"]
        W2["Windows 2<br/>192.168.10.20<br/>Cliente"]
    end
    GW["Gateway<br/>G0/0/0 192.168.10.1<br/>G0/0/1 192.168.20.254"]
    W2 -->|HTTP :5000| W1
    K --- GW
    GW --- W1
    GW --- W2
```

## Papel de pfSense (no implementado)

El diseño original incluía un firewall/router **pfSense** entre los segmentos LAN (`192.168.10.0/24`) y WAN (`192.168.20.0/24`). Su función era **autorizar el acceso de Kali Linux al servicio Flask** de Windows 1 (puerto TCP 5000) mediante reglas de firewall.

**Se descartó** porque los equipos de la universidad no permitían agregar más interfaces Ethernet (adaptadores de red), necesarias para que pfSense enlazara ambos segmentos. Por esa razón:

- La implementación final usa dos equipos Windows 10 en la LAN y mantiene Kali en un segmento independiente.
- La topología con pfSense solo se representó en la **simulación de Cisco Packet Tracer** (Figura 12).
- Sin un dispositivo que enrute y filtre entre segmentos, el acceso de Kali a la aplicación no está habilitado en esta versión, y las auditorías quedan como trabajo futuro.

> El diagrama anterior y las filas de puerta de enlace (G0/0/0 y G0/0/1) reflejan la topología diseñada; no corresponden a un equipo desplegado en el laboratorio final.

## Evidencias

Guardar en `docs/evidencias/`:

- `fig01_adaptadores_kali.png`
- `fig02_vms_virtualbox.png`
- `fig03_ip_a_kali.png`
- `fig04_ipconfig_win1.png`
- `fig05_ipconfig_win2.png`
