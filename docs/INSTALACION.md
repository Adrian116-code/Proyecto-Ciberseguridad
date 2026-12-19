# Instalación y ejecución

## 1. Laboratorio virtual

1. Instalar Oracle VirtualBox.
2. Crear dos VMs Windows 10 22H2 (Windows 1 y Windows 2) en la red virtual `RedSeguridad`.
3. Crear una VM Kali Linux en un segmento independiente.
4. Asignar IPs según [`ARQUITECTURA.md`](ARQUITECTURA.md).
5. Verificar con `ipconfig /all` (Windows) e `ip a` (Kali).

## 2. Aplicación (Windows 1)

```powershell
python --version
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python src\app.py
```

La última línea de `src/app.py` fija el servidor a la IP de Windows 1:

```python
app.run(debug=False, host='192.168.10.10', port=5000)
```

Esto permite el acceso desde Windows 2, pero implica que **la app solo arranca en un equipo que tenga esa IP** y que en Windows 1 se abre con `http://192.168.10.10:5000` (no con `127.0.0.1`). Si la ejecutas en otra máquina, cambia el host (por ejemplo a `127.0.0.1` o `0.0.0.0`).

En el primer arranque, abre la aplicación y crea la **clave maestra**. Se generan `flask_secret.key`, `autenticador/master_hash.key` y la carpeta `boveda_archivos/` (todos ignorados por git).

## 3. Firewall de Windows Defender

Permitir conexiones entrantes TCP al puerto 5000 (idealmente solo desde `192.168.10.20`):

```powershell
New-NetFirewallRule -DisplayName "Flask 5000" -Direction Inbound -Protocol TCP -LocalPort 5000 -RemoteAddress 192.168.10.20 -Action Allow
```

## 4. Acceso desde Windows 2

Abrir en el navegador: `http://192.168.10.10:5000`
