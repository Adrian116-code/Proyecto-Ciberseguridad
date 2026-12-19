# Implementación del sistema

Aplicación web **Flask** llamada **SecureFiles**. Todo lo descrito aquí corresponde al código de `src/`.

## Estructura del código

```
src/
├── app.py                        # Rutas Flask, sesión y bóveda
├── autenticador/
│   └── autenticacion.py          # Registro y verificación de la clave maestra
├── cifrado/
│   └── archivos.py               # Cifrado/descifrado AES-256-GCM
├── templates/index.html          # Interfaz web (pestañas cifrar/descifrar, medidor de fortaleza)
└── static/style.css
```

Archivos que la aplicación **genera al ejecutarse** (no están en el repositorio):

| Archivo / carpeta | Contenido |
| --- | --- |
| `src/autenticador/master_hash.key` | Hash PBKDF2-SHA256 de la clave maestra |
| `src/flask_secret.key` | Clave aleatoria de 24 bytes para firmar la sesión |
| `src/boveda_archivos/` | Archivos cifrados `.enc` |

## Rutas

| Ruta | Método | Función |
| --- | --- | --- |
| `/` | GET | Muestra configuración inicial, login o panel según el estado |
| `/configurar-clave` | POST | Registra la clave maestra (solo si aún no existe) |
| `/verificar` | POST | Valida la clave maestra e inicia sesión |
| `/cifrar` | POST | Cifra un archivo subido y lo guarda en la bóveda |
| `/descifrar` | POST | Descifra un archivo de la bóveda y lo descarga |
| `/salir` | GET | Cierra la sesión |

## Autenticación

Modelo de **clave maestra única** (no hay usuarios ni roles).

1. **Primer uso:** si no existe `master_hash.key`, la interfaz pide crear la clave maestra con confirmación. Mínimo **6 caracteres**.
2. **Almacenamiento:** se guarda solo el hash, generado con `werkzeug.security.generate_password_hash` usando `pbkdf2:sha256` y salt de 16 caracteres.
3. **Login:** `/verificar` compara la contraseña con el hash mediante `check_password_hash`. Si es correcta, `session['autenticado'] = True`; si no, se muestra "Clave maestra incorrecta." y la sesión queda en `False`.
4. **Control de acceso:** `/cifrar` y `/descifrar` rechazan la petición si la sesión no está autenticada.
5. **Sesión:** cookie firmada con la clave de `flask_secret.key`.

## Cifrado de archivos

| Parámetro | Valor |
| --- | --- |
| Algoritmo | **AES-256-GCM** (cifrado autenticado) |
| Biblioteca | `cryptography` (`AESGCM`) |
| Derivación de clave | **Scrypt** (n = 2¹⁴, r = 8, p = 1, 32 bytes) a partir de una contraseña por archivo |
| Salt | 16 bytes aleatorios (`os.urandom`) por archivo |
| Nonce | 12 bytes aleatorios por archivo |
| Límite de subida | 25 MB (`MAX_CONTENT_LENGTH`) |
| Contraseña del archivo | Mínimo 4 caracteres, distinta de la clave maestra |

**Formato del archivo `.enc`:**

```
| "SEG1" (4 B) | salt (16 B) | nonce (12 B) | ciphertext + tag GCM |
```

**Flujo de cifrado**
1. El usuario autenticado sube un archivo y escribe una contraseña.
2. Se guarda temporalmente con `secure_filename` en un directorio temporal.
3. Se cifra y se escribe como `<nombre>.enc` en `boveda_archivos/`.
4. La interfaz muestra "Cifrar Documento (.enc)": el archivo queda en la bóveda, no se descarga. El directorio temporal se elimina: **el servidor no conserva el archivo original**.

**Flujo de descifrado**
1. El usuario elige un `.enc` de la bóveda e ingresa la contraseña.
2. Se usa `os.path.basename` y se exige la extensión `.enc` para evitar *path traversal*.
3. Se verifica la cabecera `SEG1`, se deriva la clave y se descifra **en memoria**.
4. Si la contraseña es incorrecta o el archivo fue alterado, GCM lanza `InvalidTag` y se muestra "Contraseña incorrecta o archivo alterado."
5. Si es correcto, el archivo se envía como descarga.

## Notas sobre el código entregado

- `requirements.txt` incluye `pyotp` y `qrcode[pil]`, pero **el código actual no implementa TOTP ni códigos QR**. No debe describirse como doble factor.
- `app.run(host='192.168.10.10', port=5000)`: la app escucha en la IP de Windows 1, lo que permite el acceso desde Windows 2 (`http://192.168.10.10:5000`) siempre que el firewall permita el puerto 5000. Solo arranca en un equipo que tenga esa IP.
- La interfaz de escritorio `interfaz/principal.py` (Tkinter) del proyecto original no se incluyó: llama a `encrypt_file`/`decrypt_file` con 2 argumentos y las funciones actuales requieren 3, por lo que está desactualizada.
