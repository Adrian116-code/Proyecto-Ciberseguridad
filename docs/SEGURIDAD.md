# Limitaciones y mejoras propuestas

## Limitaciones

- Entorno virtual y controlado: los resultados no certifican seguridad para producción.
- El entorno Windows Server inicial presentó restricciones de instalación, por lo que se usaron dos equipos Windows 10 22H2 (servidor y cliente).
- Las pruebas de auditoría con Kali Linux están pendientes.
- No se implementó pfSense: los equipos de la universidad no permitían más interfaces Ethernet, por lo que no hay un firewall que controle el tráfico entre los segmentos LAN y WAN.

## Observaciones sobre el código actual

- Clave maestra única, sin cuentas individuales; cualquier persona autenticada ve todos los archivos de la bóveda.
- Mientras no exista clave maestra, **cualquier visitante puede crearla** al abrir la aplicación.
- **Sin límite de intentos de login:** en una prueba con 20 contraseñas incorrectas consecutivas, la aplicación procesó todas sin bloquear.
- **Sin protección CSRF:** los formularios no incluyen token.
- La comunicación es HTTP sin cifrar (el cifrado solo protege los archivos en reposo).
- `flask_secret.key` y `master_hash.key` se guardan en disco sin protección adicional.
- El host está fijo en `192.168.10.10`: el servicio queda expuesto en la red del laboratorio por HTTP, sin filtrado por origen (ver mejora 1).

## Mejoras propuestas

1. Restringir el acceso al puerto TCP 5000 a los equipos que lo necesiten.
2. Evitar credenciales predeterminadas y aplicar políticas de contraseñas.
3. Validar archivos recibidos y limitar tipos y tamaños.
4. Proteger las comunicaciones con HTTPS antes de uso fuera del laboratorio.
5. Registrar eventos de autenticación y operaciones con archivos.
6. Realizar auditorías y reconocimiento de servicios con Kali Linux.
7. Implementar control de acceso entre los segmentos LAN y WAN.
8. Añadir limitación de intentos y protección CSRF en los formularios.
9. Implementar segundo factor (`pyotp` ya figura en `requirements.txt`).
10. Crear cuentas por usuario con bóvedas separadas.
