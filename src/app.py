import io
import os
import shutil
import tempfile
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from werkzeug.utils import secure_filename
from autenticador.autenticacion import (
    existe_clave_maestra,
    registrar_clave_maestra,
    verificar_clave_maestra,
)
from cifrado.archivos import encrypt_file, decrypt_file

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024  # 25 MB

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FLASK_KEY_PATH = os.path.join(BASE_DIR, 'flask_secret.key')

# Carpeta interna en el servidor donde se almacenarán los archivos cifrados (.enc)
BOVEDA_DIR = os.path.join(BASE_DIR, 'boveda_archivos')
os.makedirs(BOVEDA_DIR, exist_ok=True)

def get_flask_secret():
    if os.path.exists(FLASK_KEY_PATH):
        with open(FLASK_KEY_PATH, 'rb') as f:
            return f.read()
    key = os.urandom(24)
    with open(FLASK_KEY_PATH, 'wb') as f:
        f.write(key)
    return key

app.secret_key = get_flask_secret()

@app.route('/')
def index():
    autenticado = bool(session.get('autenticado', False))
    configurada = existe_clave_maestra()
    
    archivos_boveda = []
    if autenticado:
        archivos_boveda = sorted([
            f for f in os.listdir(BOVEDA_DIR)
            if os.path.isfile(os.path.join(BOVEDA_DIR, f)) and f.lower().endswith('.enc')
        ])

    return render_template(
        'index.html',
        autenticado=autenticado,
        configurada=configurada,
        archivos_boveda=archivos_boveda
    )

@app.route('/configurar-clave', methods=['POST'])
def configurar_clave():
    if existe_clave_maestra():
        flash('La clave maestra ya fue configurada anteriormente.', 'error')
        return redirect(url_for('index'))

    password = request.form.get('password', '')
    confirmar = request.form.get('confirmar', '')

    if password != confirmar:
        flash('Las contraseñas no coinciden.', 'error')
        return redirect(url_for('index'))

    try:
        registrar_clave_maestra(password)
        session['autenticado'] = True
        flash('Clave maestra registrada con hash PBKDF2-SHA256. Acceso concedido.', 'success')
    except ValueError as e:
        flash(str(e), 'error')

    return redirect(url_for('index'))

@app.route('/verificar', methods=['POST'])
def verificar():
    password = request.form.get('password', '')

    if verificar_clave_maestra(password):
        session['autenticado'] = True
        flash('Clave verificada correctamente. Bienvenido.', 'success')
    else:
        session['autenticado'] = False
        flash('Clave maestra incorrecta.', 'error')

    return redirect(url_for('index'))

@app.route('/cifrar', methods=['POST'])
def cifrar():
    if not session.get('autenticado'):
        flash('Debes iniciar sesión primero.', 'error')
        return redirect(url_for('index'))

    archivo = request.files.get('archivo')
    password = request.form.get('password', '')

    if not archivo or archivo.filename == '':
        flash('Selecciona un archivo para cifrar.', 'error')
        return redirect(url_for('index'))
    if len(password) < 4:
        flash('La contraseña del archivo debe tener al menos 4 caracteres.', 'error')
        return redirect(url_for('index'))

    temp_dir = tempfile.mkdtemp()
    try:
        nombre_seguro = secure_filename(archivo.filename) or 'archivo'
        ruta_entrada = os.path.join(temp_dir, nombre_seguro)
        
        nombre_salida = f"{nombre_seguro}.enc"
        ruta_destino_boveda = os.path.join(BOVEDA_DIR, nombre_salida)

        archivo.save(ruta_entrada)
        # Se cifra y se guarda directamente dentro de la carpeta boveda_archivos del servidor
        encrypt_file(ruta_entrada, ruta_destino_boveda, password)

        flash(f"Archivo '{nombre_salida}' cifrado y guardado internamente en la bóveda.", 'success')
        return redirect(url_for('index'))
    except Exception as e:
        flash(f'Error al cifrar: {str(e)}', 'error')
        return redirect(url_for('index'))
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

@app.route('/descifrar', methods=['POST'])
def descifrar():
    if not session.get('autenticado'):
        flash('Debes iniciar sesión primero.', 'error')
        return redirect(url_for('index'))

    nombre_seleccionado = request.form.get('archivo_boveda', '')
    password = request.form.get('password', '')

    if not nombre_seleccionado:
        flash('Selecciona un archivo de la bóveda para descifrar.', 'error')
        return redirect(url_for('index'))
    if not password:
        flash('Ingresa la contraseña utilizada al cifrar.', 'error')
        return redirect(url_for('index'))

    # Sanitización estricta contra Path Traversal (ej. ../../flask_secret.key)
    nombre_seguro = os.path.basename(nombre_seleccionado)
    ruta_entrada = os.path.join(BOVEDA_DIR, nombre_seguro)

    if not os.path.isfile(ruta_entrada) or not nombre_seguro.lower().endswith('.enc'):
        flash('El archivo seleccionado no es válido o no existe en la bóveda.', 'error')
        return redirect(url_for('index'))

    temp_dir = tempfile.mkdtemp()
    try:
        nombre_salida = nombre_seguro[:-4] if nombre_seguro.lower().endswith('.enc') else f"descifrado_{nombre_seguro}"
        ruta_salida = os.path.join(temp_dir, nombre_salida)

        decrypt_file(ruta_entrada, ruta_salida, password)

        with open(ruta_salida, 'rb') as f:
            buffer_salida = io.BytesIO(f.read())
        buffer_salida.seek(0)

        return send_file(
            buffer_salida,
            as_attachment=True,
            download_name=nombre_salida,
            mimetype='application/octet-stream'
        )
    except ValueError as ve:
        flash(str(ve), 'error')
        return redirect(url_for('index'))
    except Exception as e:
        flash(f'Error al descifrar: {str(e)}', 'error')
        return redirect(url_for('index'))
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

@app.route('/salir')
def salir():
    session.clear()
    flash('Sesión cerrada correctamente.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=False, host='192.168.10.10', port=5000)