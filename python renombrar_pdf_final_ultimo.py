import os
import re
import pdfplumber

def extraer_datos_pdf(ruta_pdf):
    """
    Extrae información del vehículo y estados del PDF de forma correcta
    """
    try:
        with pdfplumber.open(ruta_pdf) as pdf:
            texto = ""
            for pagina in pdf.pages:
                texto += pagina.extract_text() + "\n"
        
        print("📄 Contenido extraído del PDF:")
        print("-" * 50)
        print(texto[:1000] + "..." if len(texto) > 1000 else texto)
        print("-" * 50)
        
        # Buscar el vehículo
        vehiculo = None
        patron_vehiculo = r"Vehicle.*?Year/Make/Model.*?(\d{4}\s+[A-Za-z]+\s+[A-Za-z]+(?:\s+[A-Za-z]+)?)"
        match_vehiculo = re.search(patron_vehiculo, texto, re.IGNORECASE | re.DOTALL)
        if match_vehiculo:
            vehiculo = match_vehiculo.group(1).strip()
            print(f"🚗 Vehículo encontrado: {vehiculo}")
        
        # Buscar estados de forma correcta
        estado_origen = None
        estado_destino = None
        
        # Buscar después de "Origin Info" hasta encontrar la primera dirección con estado
        patron_origen = r"Origin Info.*?([A-Za-z\s,]+),\s*([A-Z]{2})\s+\d{5}"
        match_origen = re.search(patron_origen, texto, re.IGNORECASE | re.DOTALL)
        if match_origen:
            ciudad_origen = match_origen.group(1).strip()
            estado_origen = match_origen.group(2).upper()
            print(f"📍 Estado de origen: {estado_origen} (en {ciudad_origen})")
        
        # Buscar después de "Destination Info" hasta encontrar la primera dirección con estado
        patron_destino = r"Destination Info.*?([A-Za-z\s,]+),\s*([A-Z]{2})\s+\d{5}"
        match_destino = re.search(patron_destino, texto, re.IGNORECASE | re.DOTALL)
        if match_destino:
            ciudad_destino = match_destino.group(1).strip()
            estado_destino = match_destino.group(2).upper()
            print(f"🎯 Estado de destino: {estado_destino} (en {ciudad_destino})")
        
        # Si encontramos el mismo estado para origen y destino, buscar más específicamente
        if estado_origen and estado_destino and estado_origen == estado_destino:
            print("⚠️ Mismo estado detectado, buscando más específicamente...")
            
            # Buscar todas las direcciones con estado + código postal
            direcciones = re.findall(r"([A-Za-z\s,]+),\s*([A-Z]{2})\s+\d{5}", texto, re.IGNORECASE)
            print(f"🔍 Todas las direcciones encontradas: {direcciones}")
            
            # Buscar específicamente las direcciones que están en las secciones Origin y Destination
            for direccion in direcciones:
                if len(direccion) == 2:
                    ciudad, estado = direccion
                    ciudad_limpia = ciudad.strip()
                    
                    # Verificar si está en la sección Origin
                    if re.search(rf"Origin.*?{re.escape(ciudad_limpia)}", texto, re.IGNORECASE | re.DOTALL):
                        if not estado_origen or estado_origen == estado.upper():
                            estado_origen = estado.upper()
                            print(f"📍 Estado de origen corregido: {estado_origen} (en {ciudad_limpia})")
                    
                    # Verificar si está en la sección Destination
                    elif re.search(rf"Destination.*?{re.escape(ciudad_limpia)}", texto, re.IGNORECASE | re.DOTALL):
                        if not estado_destino or estado_destino == estado.upper():
                            estado_destino = estado.upper()
                            print(f"🎯 Estado de destino corregido: {estado_destino} (en {ciudad_limpia})")
        
        # Verificar que tenemos ambos estados
        if estado_origen and estado_destino:
            print(f"✅ Estados finales: {estado_origen}-{estado_destino}")
            
            if vehiculo:
                nombre_vehiculo = vehiculo.strip()
                nombre_vehiculo = re.sub(r'\s+', ' ', nombre_vehiculo)
                nuevo_nombre = f"{nombre_vehiculo} {estado_origen}-{estado_destino}.pdf"
                return nuevo_nombre
            else:
                print("⚠️ Vehículo no encontrado")
                return None
        else:
            print("⚠️ Estados no encontrados")
            return None
            
    except Exception as e:
        print(f"❌ Error al procesar el PDF: {e}")
        return None

def renombrar_pdf(ruta_pdf):
    """
    Renombra el archivo PDF basándose en su contenido
    """
    if not os.path.exists(ruta_pdf):
        print(f"❌ El archivo {ruta_pdf} no existe.")
        return
    
    print(f"🔄 Procesando: {ruta_pdf}")
    
    nuevo_nombre = extraer_datos_pdf(ruta_pdf)
    if nuevo_nombre:
        carpeta = os.path.dirname(ruta_pdf) or "."
        nueva_ruta = os.path.join(carpeta, nuevo_nombre)
        
        # Verificar si ya existe un archivo con ese nombre
        contador = 1
        nombre_base = nuevo_nombre.replace('.pdf', '')
        while os.path.exists(nueva_ruta):
            nuevo_nombre = f"{nombre_base} ({contador}).pdf"
            nueva_ruta = os.path.join(carpeta, nuevo_nombre)
            contador += 1
        
        if contador > 1:
            print(f"📝 Archivo renombrado a: {nuevo_nombre} (para evitar duplicados)")
        
        try:
            os.rename(ruta_pdf, nueva_ruta)
            print(f"✅ Renombrado exitosamente a: {nuevo_nombre}")
        except Exception as e:
            print(f"❌ Error al renombrar: {e}")
    else:
        print("⚠️ No se encontraron datos suficientes para renombrar.")

def procesar_todos_los_dispatch():
    """
    Procesa todos los archivos PDF que contengan 'Dispatch' en su nombre
    """
    import glob
    
    archivos_dispatch = glob.glob("*Dispatch*.pdf")
    
    if not archivos_dispatch:
        print("❌ No se encontraron archivos PDF con 'Dispatch' en el nombre.")
        return
    
    print(f"🔍 Encontrados {len(archivos_dispatch)} archivo(s) con 'Dispatch':")
    for archivo in archivos_dispatch:
        print(f"   - {archivo}")
    
    print("\n" + "="*60)
    
    for i, archivo in enumerate(archivos_dispatch, 1):
        print(f"\n📄 Procesando archivo {i}/{len(archivos_dispatch)}: {archivo}")
        print("-" * 50)
        renombrar_pdf(archivo)
        print("-" * 50)
    
    print(f"\n✅ Procesamiento completado. {len(archivos_dispatch)} archivo(s) procesado(s).")

if __name__ == "__main__":
    procesar_todos_los_dispatch()
