# 🔐 Sistema web de autenticación y cifrado de archivos en un laboratorio virtual

Proyecto final del curso **Seguridad Informática** (2026).
Aplicación web **SecureFiles**, en **Python + Flask**, que se ejecuta dentro de un laboratorio virtual con VirtualBox. Protege el acceso con una **clave maestra** (hash PBKDF2-SHA256) y guarda los archivos en una **bóveda cifrada con AES-256-GCM**. El proyecto incluye además pruebas de conectividad y exposición del servicio entre equipos.

> ⚠️ **Aviso:** este proyecto es académico y se ejecuta en un entorno virtual controlado. Sus resultados **no constituyen una certificación de seguridad** para entornos de producción.

---

## 👥 Equipo

| Integrante |
| --- |
| De la Puente Huamaní, Adrian Jesús |
| Llanos Parraguez, Carlos Eduardo |
| Malasquez Aquino, Diego Ruebn |
| Tenorio Sánchez, Maruizio Sebastián |

**Docente:** Charles Dumar Camasca

---

## 🎯 Objetivos

**General:** implementar y evaluar, en un laboratorio virtual, un sistema web de autenticación y cifrado de archivos, verificando la comunicación entre equipos y la exposición del servicio mediante herramientas de pruebas de seguridad.

**Específicos:**

- Configurar un entorno virtual con dos equipos Windows 10 22H2.
- Ejecutar la aplicación Flask desde Windows 1.
- Comprobar el acceso desde Windows 2 (usuario final).
- Mantener Kali Linux en una red independiente para futuras auditorías.
- Documentar resultados y proponer mejoras de seguridad.

---

## 🔒 Funcionalidades

- **Autenticación:** clave maestra creada en el primer uso (mínimo 6 caracteres), almacenada solo como hash PBKDF2-SHA256 con salt. Las operaciones con archivos exigen sesión autenticada.
- **Cifrado:** cada archivo se cifra con **AES-256-GCM**; la clave se deriva con **Scrypt** a partir de una contraseña propia del archivo, con salt y nonce aleatorios.
- **Bóveda:** los archivos cifrados (`.enc`) se guardan en el servidor; el original no se conserva.
- **Descifrado:** se verifica integridad (GCM) y la descarga se hace desde memoria. Hay protección contra *path traversal*.
- Límite de subida de 25 MB.
- Interfaz web con indicador de fortaleza de contraseña, panel "Arquitectura" con las especificaciones criptográficas y pestañas de cifrado/descifrado.

Detalle técnico en [`docs/IMPLEMENTACION.md`](docs/IMPLEMENTACION.md).

## 🗺️ Arquitectura del laboratorio

| Equipo | Sistema | IP | Rol |
| --- | --- | --- | --- |
| Windows 1 | Windows 10 22H2 + Python/Flask | `192.168.10.10` | Servidor: ejecuta la aplicación web |
| Windows 2 | Windows 10 22H2 | `192.168.10.20` | Cliente: simula un usuario final |
| Kali Linux | Kali Linux | `192.168.20.10` | Máquina independiente para futuras auditorías |
| Gateway LAN | G0/0/0 | `192.168.10.1/24` | Puerta de enlace LAN |
| Gateway WAN | G0/0/1 | `192.168.20.254/24` | Puerta de enlace WAN |

- **LAN** (`192.168.10.0/24`, red `RedSeguridad`): Windows 1 y Windows 2.
- **WAN** (`192.168.20.0/24`): Kali Linux, separado de los equipos Windows.
- Servicio web expuesto en el **puerto TCP 5000**.

> **Sobre pfSense:** el diseño original lo contemplaba como firewall entre LAN y WAN para permitir el acceso de Kali a la aplicación. Se descartó porque los equipos de la universidad no permitían agregar más interfaces Ethernet; solo se representó en la simulación de Packet Tracer y queda como trabajo futuro.

Más detalle en [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md).

---

## 🧰 Tecnologías

- Oracle VirtualBox
- Kali Linux
- Windows 10 22H2
- Python 3 y Flask
- `cryptography` (AES-256-GCM y Scrypt) y Werkzeug (PBKDF2-SHA256)
- Firewall de Windows Defender
- Cisco Packet Tracer (simulación de topología)

---

## 📁 Estructura del repositorio

```
.
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── src/
│   ├── app.py                 # Rutas Flask y bóveda
│   ├── autenticador/          # Clave maestra (PBKDF2-SHA256)
│   ├── cifrado/               # AES-256-GCM + Scrypt
│   ├── templates/             # index.html
│   └── static/                # style.css
├── docs/
│   ├── ARQUITECTURA.md        # Topología, IPs y red
│   ├── IMPLEMENTACION.md      # Autenticación y cifrado
│   ├── INSTALACION.md         # Despliegue del laboratorio y la app
│   ├── PRUEBAS.md             # Pruebas y resultados
│   ├── SEGURIDAD.md           # Limitaciones y mejoras
│   └── evidencias/            # Capturas (Figuras 1 a 14)
└── informe/                   # Informe final .docx (opcional)
```

---

## 🚀 Ejecución rápida (Windows 1)

```powershell
git clone https://github.com/<usuario>/seguridad-auth-cifrado-lab.git
cd seguridad-auth-cifrado-lab

python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

python src\app.py
```

> ℹ️ `src/app.py` está configurado con `host='192.168.10.10'` (la IP de Windows 1 en el laboratorio), por lo que **debe ejecutarse en ese equipo** y permitir el puerto TCP 5000 en el firewall. Para correrlo en otra máquina, cambia el host en la última línea (por ejemplo a `127.0.0.1` o `0.0.0.0`). Desde Windows 2 se accede en:

```
http://192.168.10.10:5000
```

Guía completa en [`docs/INSTALACION.md`](docs/INSTALACION.md).

---

## ✅ Estado del proyecto

| Prueba | Resultado | Evidencia |
| --- | --- | --- |
| Conectividad Kali → Windows 1 | Por documentar | Figura 13 |
| Conectividad Windows 2 → Windows 1 | Por documentar | Figura 14 |
| Acceso web desde Windows 2 (puerto 5000) | Por documentar | Figura 8 |
| Autenticación (clave maestra) | Implementada en código; falta captura | Figura 9 |
| Cifrado y descifrado AES-256-GCM | Implementado en código; falta captura | Figuras 10 y 11 |

Las auditorías con Kali Linux (reconocimiento de servicios, análisis de vulnerabilidades) quedan como **trabajo futuro**.

---

## 🔧 Mejoras propuestas

- Restringir el acceso al puerto TCP 5000 solo a los equipos necesarios.
- Evitar credenciales predeterminadas y aplicar políticas de contraseñas.
- Validar archivos recibidos y limitar tipos y tamaños.
- Usar HTTPS antes de salir del laboratorio.
- Registrar eventos de autenticación y operaciones con archivos.
- Auditar con Kali Linux (p. ej. Nmap).
- Control de acceso entre los segmentos LAN y WAN.

Ver [`docs/SEGURIDAD.md`](docs/SEGURIDAD.md).

---

## 📚 Referencias

- Kali Linux. *Kali Linux documentation*. https://www.kali.org/docs/
- Nmap Project. *Nmap reference guide*. https://nmap.org/book/man.html
- Oracle. *Oracle VM VirtualBox user manual*. https://www.virtualbox.org/manual/
- Pallets Projects. *Flask documentation*. https://flask.palletsprojects.com/es/stable/
- Python Software Foundation. *Python 3 documentation*. https://docs.python.org/3/

---

## 📄 Licencia

Proyecto académico. Distribuido bajo licencia MIT (ver [`LICENSE`](LICENSE)).
