# Pruebas de conectividad y seguridad

> Cada resultado debe vincularse con su captura y describir qué demuestra y qué no.

## Simulación en Cisco Packet Tracer

La simulación incluye el firewall pfSense del diseño original, que no se pudo desplegar en el laboratorio real (ver [`ARQUITECTURA.md`](ARQUITECTURA.md)).

Representación de la topología de red y la comunicación entre equipos, incluyendo las redes WAN y LAN y las reglas que permiten el acceso al servicio Flask por el puerto TCP 5000 (Figura 12).

## Pruebas

| # | Prueba | Origen → Destino | Comando | Resultado | Evidencia |
| --- | --- | --- | --- | --- | --- |
| 1 | Ping | Kali → Windows 1 | `ping 192.168.10.10` | _Por completar_ | `fig13_ping_kali_win1.png` |
| 2 | Ping | Windows 2 → Windows 1 | `ping 192.168.10.10` | _Por completar_ | `fig14_ping_win2_win1.png` |
| 3 | Acceso web | Windows 2 → Windows 1 | Navegador, `http://192.168.10.10:5000` | _Por completar_ | `fig08_web_win2.png` |
| 4 | Credenciales incorrectas | Navegador | Formulario de login | _Por completar_ | `fig09_login_fallido.png` |
| 5 | Archivo cifrado | Aplicación | Subir/cifrar archivo | _Por completar_ | `fig10_archivo_cifrado.png` |
| 6 | Descifrado | Aplicación | Descifrar archivo | _Por completar_ | `fig11_descifrado.png` |

## Autenticación (según `src/`)

- Primer uso: formulario para crear la clave maestra con confirmación (mín. 6 caracteres).
- Validación: comparación contra el hash PBKDF2-SHA256 almacenado.
- Credenciales incorrectas: mensaje "Clave maestra incorrecta." y sesión no autenticada (Figura 9).
- No hay usuarios múltiples, bloqueo por intentos ni segundo factor.

## Cifrado de archivos (según `src/`)

- Algoritmo: **AES-256-GCM**; biblioteca: `cryptography`.
- Clave derivada con **Scrypt** (n=2¹⁴, r=8, p=1) y contraseña propia del archivo.
- El original no se conserva en el servidor; se guarda `<nombre>.enc` en `boveda_archivos/` (Figura 10).
- Descifrado con contraseña incorrecta o archivo alterado: "Contraseña incorrecta o archivo alterado." (Figura 11).

## Pruebas funcionales de la aplicación (verificadas sobre `src/`)

| Prueba | Resultado |
| --- | --- |
| Cifrar sin sesión iniciada | Rechazado ("Debes iniciar sesión primero.") |
| Registro de clave maestra | Correcto; acceso concedido |
| Login con clave incorrecta | Rechazado |
| Login con clave correcta | Acceso concedido |
| Cifrado de un archivo | Genera `<nombre>.enc` en `boveda_archivos/` |
| Descifrado con contraseña correcta | Descarga el contenido original |
| Descifrado con contraseña incorrecta | "Contraseña incorrecta o archivo alterado." |
| *Path traversal* (`../flask_secret.key`) | Bloqueado |
| 20 intentos de login fallidos seguidos | No hay bloqueo ni retardo (debilidad documentada) |

## Trabajo futuro con Kali Linux

Reconocimiento de servicios (p. ej. `nmap -sV -p 5000 192.168.10.10`) y análisis de vulnerabilidades. Aún no forman parte de la implementación actual.
