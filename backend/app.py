import os
import psycopg2
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)
# Habilitar CORS para que el Frontend (en otro puerto/IP) pueda hablarnos
CORS(app)

def get_db_connection():
    try:
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST'),
            database=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASS')
        )
        return conn
    except Exception as e:
        print(f"Error conectando a la BD: {e}")
        return None

@app.route('/api/estudiantes', methods=['GET'])
def obtener_estudiantes():
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "No hay conexión con la Capa de Datos"}), 500
    
    cur = conn.cursor()
    cur.execute('SELECT id, nombre, carrera, fecha_registro FROM estudiantes ORDER BY id DESC;')
    estudiantes = cur.fetchall()
    cur.close()
    conn.close()
    
    # Formatear respuesta JSON
    lista = []
    for est in estudiantes:
        lista.append({
            'id': est[0],
            'nombre': est[1],
            'carrera': est[2],
            'fecha': est[3]
        })
    return jsonify(lista)

@app.route('/api/estudiantes', methods=['POST'])
def registrar_estudiante():
    nuevo_estudiante = request.get_json()
    nombre = nuevo_estudiante.get('nombre')
    carrera = nuevo_estudiante.get('carrera')
    
    if not nombre or not carrera:
        return jsonify({"error": "Datos incompletos"}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Error de BD"}), 500

    cur = conn.cursor()
    cur.execute('INSERT INTO estudiantes (nombre, carrera) VALUES (%s, %s) RETURNING id;', (nombre, carrera))
    conn.commit()
    nuevo_id = cur.fetchone()[0]
    cur.close()
    conn.close()
    
    return jsonify({"mensaje": "Estudiante registrado en Capa 3", "id": nuevo_id}), 201

if __name__ == '__main__':
    # host='0.0.0.0' es vital para que funcione en la red de Proxmox
    app.run(debug=True, host='0.0.0.0', port=int(os.getenv('PORT', 5000)))