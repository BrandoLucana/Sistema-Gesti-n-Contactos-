from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import logging

# ==================== CONFIGURACIÓN ====================
app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'clave_secreta_flask_2026'

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# ==================== CONEXIÓN A BD ====================
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host='database-mysql.ch1fwmj9rqck.us-east-1.rds.amazonaws.com',  
            user='brando',         
            password='Brando123!', 
            database='sistema_gestion_contactos',
            port=3306,
            charset='utf8mb4',
            connect_timeout=10
        )
        if conn.is_connected():
            logger.info("Conexión a RDS establecida exitosamente")
            return conn
        else:
            logger.error("No se pudo establecer conexión a RDS")
            return None
    except mysql.connector.Error as err:
        logger.error(f"Error de conexión a RDS: {err}")
        return None
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        return None

# ==================== LISTA DE INTERESES ====================
INTERESES = [
    'Consultoría en TI',
    'Desarrollo de Software',
    'Marketing Digital',
    'Servicios de Nube (AWS)',
    'Ciberseguridad',
    'Otro'
]

# ==================== RUTAS ====================
@app.route('/')
def index():
    conn = get_db_connection()
    leads = []
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM leads ORDER BY fecha_registro DESC")
            leads = cursor.fetchall()
            cursor.close()
            conn.close()
        except Exception as e:
            logger.error(f"Error al obtener leads: {e}")
            flash('Error al cargar los leads', 'error')
    return render_template('index.html', leads=leads, intereses=INTERESES)

@app.route('/crear', methods=['POST'])
def crear():
    if request.method == 'POST':
        nombre_completo = request.form['nombre_completo']
        correo = request.form['correo']
        telefono = request.form['telefono']
        interes = request.form['interes']

        if not all([nombre_completo, correo, telefono, interes]):
            flash('Todos los campos son obligatorios', 'error')
            return redirect(url_for('index'))

        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                # Verificar si el correo ya existe
                cursor.execute("SELECT id FROM leads WHERE correo = %s", (correo,))
                if cursor.fetchone():
                    flash('El correo electrónico ya está registrado', 'error')
                    cursor.close()
                    conn.close()
                    return redirect(url_for('index'))
                
                # Insertar nuevo lead
                cursor.execute(
                    "INSERT INTO leads (nombre_completo, correo, telefono, interes) VALUES (%s, %s, %s, %s)",
                    (nombre_completo, correo, telefono, interes)
                )
                conn.commit()
                cursor.close()
                conn.close()
                flash('Lead registrado exitosamente!', 'success')
            except Exception as e:
                logger.error(f"Error al crear lead: {e}")
                flash('Error al registrar el lead', 'error')
    return redirect(url_for('index'))

@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    conn = get_db_connection()
    lead = None
    
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM leads WHERE id = %s", (id,))
            lead = cursor.fetchone()
            cursor.close()
            
            if not lead:
                flash('Lead no encontrado', 'error')
                conn.close()
                return redirect(url_for('index'))
            
            if request.method == 'POST':
                nombre_completo = request.form['nombre_completo']
                correo = request.form['correo']
                telefono = request.form['telefono']
                interes = request.form['interes']
                
                if not all([nombre_completo, correo, telefono, interes]):
                    flash('Todos los campos son obligatorios', 'error')
                    conn.close()
                    return redirect(url_for('editar', id=id))
                
                # Verificar correo único (excepto para este lead)
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM leads WHERE correo = %s AND id != %s", (correo, id))
                if cursor.fetchone():
                    flash('El correo electrónico ya está registrado por otro usuario', 'error')
                    cursor.close()
                    conn.close()
                    return redirect(url_for('editar', id=id))
                
                # Actualizar lead
                cursor.execute(
                    "UPDATE leads SET nombre_completo = %s, correo = %s, telefono = %s, interes = %s WHERE id = %s",
                    (nombre_completo, correo, telefono, interes, id)
                )
                conn.commit()
                cursor.close()
                conn.close()
                flash('Lead actualizado exitosamente!', 'success')
                return redirect(url_for('index'))
            
            conn.close()
        except Exception as e:
            logger.error(f"Error al editar lead: {e}")
            flash('Error al editar el lead', 'error')
            if conn.is_connected():
                conn.close()
            return redirect(url_for('index'))
    
    return render_template('index.html', lead=lead, leads=[], intereses=INTERESES, edicion=True)

@app.route('/eliminar/<int:id>', methods=['POST'])
def eliminar(id):
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM leads WHERE id = %s", (id,))
            conn.commit()
            cursor.close()
            conn.close()
            flash('Lead eliminado exitosamente!', 'success')
        except Exception as e:
            logger.error(f"Error al eliminar lead: {e}")
            flash('Error al eliminar el lead', 'error')
    return redirect(url_for('index'))

# ==================== CREAR TABLA SI NO EXISTE ====================
def init_db():
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS leads (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre_completo VARCHAR(200) NOT NULL,
                    correo VARCHAR(100) UNIQUE NOT NULL,
                    telefono VARCHAR(20) NOT NULL,
                    interes VARCHAR(100) NOT NULL,
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            cursor.close()
            conn.close()
            logger.info("Tabla leads verificada/creada exitosamente")
        except Exception as e:
            logger.error(f"Error al inicializar BD: {e}")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
