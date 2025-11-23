import streamlit as st
import pandas as pd


# 1. LÓGICA DEL SISTEMA


class SistemaVerificadorIDs:
    def __init__(self, tamano_tabla=13):
        self.m = tamano_tabla
        self.tabla = [None] * self.m
        self.historial_estados = [] 

    def registrar_estado(self, mensaje):
        # Guarda el mensaje al principio para ver lo más reciente arriba
        self.historial_estados.insert(0, mensaje)

    def validar_id(self, id_str):
        limpio = id_str.replace("-", "").upper()
        
        if len(limpio) != 10:
            self.registrar_estado(f" ID {id_str}: Longitud incorrecta.")
            return False, limpio

        cuerpo = limpio[:9]
        verificador = limpio[9]

        if not cuerpo.isdigit():
            self.registrar_estado(f" ID {id_str}: Formato no numérico.")
            return False, limpio

        suma = 0
        for i, digito in enumerate(cuerpo):
            peso = i + 1
            suma += int(digito) * peso
        
        calculado = suma % 11
        caracter_esperado = 'X' if calculado == 10 else str(calculado)

        es_valido = (caracter_esperado == verificador)

        if not es_valido:
            self.registrar_estado(f" ID {limpio} Inválido. (Esperaba: {caracter_esperado}, Recibió: {verificador})")
        
        return es_valido, limpio

    def funcion_hash(self, id_limpio):
        valor_numerico = int(id_limpio[:9])
        return valor_numerico % self.m

    def insertar(self, id_str):
        es_valido, limpio = self.validar_id(id_str)
        
        if es_valido:
            indice_inicial = self.funcion_hash(limpio)
            indice = indice_inicial
            intentos = 0

            while intentos < self.m:
                if self.tabla[indice] is None: # Celda vacía
                    self.tabla[indice] = limpio
                    msg = f" ID {limpio} Insertado en celda {indice}"
                    if intentos > 0:
                        msg += f" (tras {intentos} colisiones)"
                    self.registrar_estado(msg)
                    return True, "Exito"
                
                if self.tabla[indice] == limpio: # Duplicado
                    self.registrar_estado(f" ID {limpio} Duplicado en celda {indice}.")
                    return False, "Duplicado"

                # Colisión
                self.registrar_estado(f"🔄 Colisión en {indice} con ID {limpio}. Buscando siguiente...")
                indice = (indice + 1) % self.m
                intentos += 1
            
            self.registrar_estado(f" Tabla llena. No se pudo insertar {limpio}.")
            return False, "Lleno"
        return False, "Invalido"

    def eliminar(self, id_str):
        # Búsqueda simple para eliminar
        limpio = id_str.replace("-", "").upper()
        # En hash real la búsqueda es igual a insertar, se simplifica iterando
        # para asegurar que se encontró visualmente para la tarea.
        try:
            idx = self.tabla.index(limpio)
            self.tabla[idx] = None
            self.registrar_estado(f" ID {limpio} eliminado de la celda {idx}.")
            return True
        except ValueError:
            self.registrar_estado(f" ID {limpio} no encontrado para eliminar.")
            return False

    # Método para devolver las reglas lógicas evaluadas como diccionario
    def obtener_reglas_logicas(self):
        celdas_ocupadas = [x for x in self.tabla if x is not None]
        total_ocupadas = len(celdas_ocupadas)
        
        # Reglas
        r1 = (total_ocupadas == len(self.tabla)) or (None in self.tabla) # Implicación P->Q equiv ~P v Q
        r2 = all(len(x) == 10 for x in celdas_ocupadas) # Universal
        r3 = any(x is None for x in self.tabla) # Existencial
        r4 = len(celdas_ocupadas) == len(set(celdas_ocupadas)) # Unicidad
        r5 = (total_ocupadas > 0) and (len(self.tabla) == self.m) # Conjunción
        
        return {
            "1. (Implicación) Si tabla llena -> No hay vacíos": "Verdadero" if r1 else "Falso",
            "2. (Universal) Todo ID tiene longitud 10": "Verdadero" if r2 else "Falso",
            "3. (Existencial) Existe al menos una celda vacía": "Verdadero" if r3 else "Falso",
            "4. (Negación) No existen IDs repetidos": "Verdadero" if r4 else "Falso",
            "5. (Conjunción) Hay datos Y tamaño correcto": "Verdadero" if r5 else "Falso",
        }


# 2. INTERFAZ GRÁFICA CON STREAMLIT


st.set_page_config(page_title="Verificador de IDs - Hash", layout="wide")

st.title(" Sistema Verificador de IDs con Hashing")
st.markdown("Proyecto de Matemática Discreta | Validación Módulo 11 + Tabla Hash")

# --- Inicialización del Estado (Memoria) ---
if 'sistema' not in st.session_state:
    st.session_state.sistema = SistemaVerificadorIDs(tamano_tabla=13)

sistema = st.session_state.sistema

# --- Barra Lateral: Controles ---
with st.sidebar:
    st.header(" Panel de Control")
    
    input_id = st.text_input("Ingresar ID (Formato: 0-8065-0959-7)")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Insertar ID", type="primary"):
            if input_id:
                sistema.insertar(input_id)
            else:
                st.warning("Escribe un ID")
    
    with col2:
        if st.button("Eliminar ID"):
            if input_id:
                sistema.eliminar(input_id)

    st.divider()
    st.info("Ejemplos para probar:")
    st.code("0-8065-0959-7 (Válido)\n1-2345-6789-X (Válido)\n0-3215-4687-5 (Inválido)")
    
    if st.button("Reiniciar Sistema"):
        st.session_state.sistema = SistemaVerificadorIDs(tamano_tabla=13)
        st.rerun()

# --- Área Principal ---

col_tabla, col_logs = st.columns([1, 1])

with col_tabla:
    st.subheader(" Tabla Hash (Memoria)")
    
    # Convierte la lista interna a un DataFrame de Pandas para que se vea bonito
    datos_tabla = {
        "Índice (Hash)": list(range(sistema.m)),
        "Contenido (ID)": [val if val else "--- Vacío ---" for val in sistema.tabla]
    }
    df = pd.DataFrame(datos_tabla)
    # Colorear las celdas vacías vs ocupadas
    st.dataframe(df, use_container_width=True, height=500)

with col_logs:
    st.subheader(" Cadena de Estados (Bitácora)")
    # Mostrar el historial como una lista
    for evento in sistema.historial_estados:
        if "✅" in evento:
            st.success(evento)
        elif "❌" in evento or "⛔" in evento:
            st.error(evento)
        elif "🔄" in evento:
            st.warning(evento)
        else:
            st.info(evento)

# --- Sección Inferior: Reglas Lógicas ---
st.divider()
st.subheader(" Evaluación de Reglas Lógicas (Tiempo Real)")

reglas = sistema.obtener_reglas_logicas()

cols_reglas = st.columns(3)
idx = 0
for regla, resultado in reglas.items():
    with cols_reglas[idx % 3]:
        st.metric(label=regla, value=resultado, delta="OK" if resultado == "Verdadero" else "FAIL")
    idx += 1