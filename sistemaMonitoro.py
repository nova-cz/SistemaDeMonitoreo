import cv2
import numpy as np

# 1. INICIALIZACIÓN
print("Iniciando sistema de detección de movimiento...")

# Variable global para controlar la pausa
video_pausado = False
continuar_video = False

# 2. CAPTURA DE VIDEO
cap = cv2.VideoCapture('video2.mp4')

if not cap.isOpened():
    print("Error: No se pudo abrir el archivo 'video.mp4'")
    exit()

fps = int(cap.get(cv2.CAP_PROP_FPS))
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f"Video cargado: {fps} FPS, {total_frames} fotogramas totales")

# 3. CREACIÓN DEL FONDO DE REFERENCIA
print("Creando imagen de fondo de referencia...")
frames_for_background = []

for i in range(50):
    ret, frame = cap.read()
    if not ret:
        print(f"Advertencia: Solo se pudieron leer {i} fotogramas para el fondo")
        break
    # OPERACIÓN: Conversión de espacio de color BGR a escala de grises
    # Reduce la información de 3 canales (RGB) a 1 canal (intensidad)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # MEJORA: Ecualización del histograma para mejorar contraste en escenas oscuras
    gray = cv2.equalizeHist(gray)
    frames_for_background.append(gray)

# OPERACIÓN: Promediado de imágenes (reducción de ruido)
# Calcula el promedio píxel a píxel de múltiples frames para crear un fondo limpio
background = np.mean(frames_for_background, axis=0).astype(np.uint8)
print("Fondo de referencia creado exitosamente")

# Función para crear la ventana de alerta
def crear_ventana_alerta(frame_con_movimiento, frame_number):
    # OPERACIÓN: Creación de imagen sintética (matriz de ceros)
    # Crea una imagen vacía (negra) de 3 canales (BGR)
    alerta_height = 700
    alerta_width = 1100
    alerta = np.zeros((alerta_height, alerta_width, 3), dtype=np.uint8)
    
    # OPERACIÓN: Crear gradiente de fondo (rojo oscuro a rojo brillante)
    # Hace la ventana más atractiva visualmente - SOLO ROJO
    for i in range(alerta_height):
        # Gradiente vertical de rojo oscuro arriba a rojo brillante abajo
        intensity = int(150 + (i / alerta_height) * 80)
        alerta[i, :] = (0, 0, intensity)  # BGR: solo canal rojo
    
    # OPERACIÓN: Marco decorativo exterior - SOLO BLANCO
    cv2.rectangle(alerta, (10, 10, 1090, 690), (255, 255, 255), 5)
    cv2.rectangle(alerta, (15, 15, 1085, 685), (255, 255, 255), 2)
    
    # TÍTULO Y INFO EN UNA LÍNEA - Fuente más pequeña para que se vea completo
    cv2.putText(alerta, "ALERTA!", (80, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
    
    cv2.putText(alerta, f"Movimiento Detectado - Frame: {frame_number}", (380, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    
    # OPERACIÓN: Marco decorativo para el frame - SOLO BLANCO
    # Marco más grande para el frame (aprovecha el espacio ganado)
    cv2.rectangle(alerta, (50, 90, 1050, 580), (255, 255, 255), 8)
    cv2.rectangle(alerta, (60, 100, 1040, 570), (255, 255, 255), 3)
    
    # OPERACIÓN: Redimensionamiento de imagen con interpolación de alta calidad
    # INTER_CUBIC proporciona mejor calidad visual - Frame más grande
    frame_grande = cv2.resize(frame_con_movimiento, (970, 460), interpolation=cv2.INTER_CUBIC)
    
    # OPERACIÓN: ROI (Region of Interest) - Insertar frame
    alerta[105:565, 65:1035] = frame_grande
    
    # OPERACIÓN: Caja de instrucciones con diseño moderno
    # Fondo oscuro para contraste
    cv2.rectangle(alerta, (250, 600, 850, 670), (0, 0, 80), -1)
    # Borde blanco
    cv2.rectangle(alerta, (250, 600, 850, 670), (255, 255, 255), 4)
    
    # Texto de instrucciones EN UNA LÍNEA
    cv2.putText(alerta, "Presiona ESPACIO para continuar", (280, 645),
                cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 3)
    
    # OPERACIÓN: Añadir esquinas decorativas - SOLO BLANCO
    cv2.circle(alerta, (30, 30), 10, (255, 255, 255), -1)
    cv2.circle(alerta, (1070, 30), 10, (255, 255, 255), -1)
    cv2.circle(alerta, (30, 670), 10, (255, 255, 255), -1)
    cv2.circle(alerta, (1070, 670), 10, (255, 255, 255), -1)
    
    return alerta

# Función para crear la ventana combinada (Video + Alerta)
def crear_ventana_combinada(frame_video, frame_alerta=None, frame_number=0):
    # Dimensiones de la ventana combinada
    video_height, video_width = frame_video.shape[:2]
    
    # Redimensionar video a un tamaño fijo para consistencia
    video_resized = cv2.resize(frame_video, (640, 480))
    
    # Si hay alerta, mostrarla; si no, crear espacio vacío
    if frame_alerta is not None:
        alerta_resized = cv2.resize(frame_alerta, (640, 480))
    else:
        # Crear panel vacío con gradiente gris
        alerta_resized = np.zeros((480, 640, 3), dtype=np.uint8)
        for i in range(480):
            intensity = int(40 + (i / 480) * 40)
            alerta_resized[i, :] = (intensity, intensity, intensity)
        
        # Texto informativo cuando no hay alerta
        cv2.putText(alerta_resized, "Esperando movimiento...", (120, 240),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (150, 150, 150), 2)
    
    # OPERACIÓN: Concatenación horizontal de imágenes
    # Une el video y la alerta lado a lado
    ventana_combinada = np.hstack([video_resized, alerta_resized])
    
    # Agregar separador vertical
    cv2.line(ventana_combinada, (640, 0), (640, 480), (255, 255, 255), 3)
    
    # Títulos en la parte superior
    cv2.putText(ventana_combinada, "VIDEO EN VIVO", (200, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    
    # Solo mostrar título "ALERTA MOVIMIENTO" si NO hay una alerta activa
    # (para evitar que se encime con el texto de la alerta)
    if frame_alerta is None:
        cv2.putText(ventana_combinada, "ALERTA MOVIMIENTO", (800, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    
    return ventana_combinada

# 4. BUCLE PRINCIPAL
print("Iniciando detección de movimiento...")
print("Presiona 'q' para salir")
print("Cuando se detecte movimiento, presiona 'ESPACIO' para continuar")

frame_number = 50
frames_to_skip = fps  # Procesar solo 1 frame por segundo
ultimo_frame_alerta = None  # Almacena el último frame donde se detectó movimiento

while True:
    # Si el video está pausado, esperar a que se presione espacio
    if video_pausado:
        # Mostrar la ventana combinada mientras está pausado
        if ultimo_frame_alerta is not None:
            ventana_alerta = crear_ventana_alerta(ultimo_frame_alerta, frame_number)
            ventana_combinada = crear_ventana_combinada(ultimo_frame_alerta, ventana_alerta, frame_number)
            cv2.imshow('Sistema de Monitoreo - Video y Alertas', ventana_combinada)
        
        key = cv2.waitKey(100) & 0xFF
        if key == ord(' '):  # Espacio para continuar
            video_pausado = False
            continuar_video = True
            print(f"Continuando desde el fotograma {frame_number}...")
        elif key == ord('q'):
            break
        continue
    
    # Leer el siguiente fotograma
    ret, frame = cap.read()
    
    if not ret:
        print("\nFin del video alcanzado")
        break
    
    frame_number += 1
    
    # Solo procesar detección cada segundo (saltar frames)
    if frame_number % frames_to_skip != 0:
        # Mostrar el frame sin procesamiento en ventana combinada
        cv2.putText(frame, f"Frame: {frame_number}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Crear ventana combinada con el último frame de alerta (si existe)
        if ultimo_frame_alerta is not None:
            ventana_alerta = crear_ventana_alerta(ultimo_frame_alerta, frame_number)
            ventana_combinada = crear_ventana_combinada(frame, ventana_alerta, frame_number)
        else:
            ventana_combinada = crear_ventana_combinada(frame, None, frame_number)
        
        cv2.imshow('Sistema de Monitoreo - Video y Alertas', ventana_combinada)
        
        # Espera mínima para que el video avance rápido
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            print("\nDetección interrumpida por el usuario")
            break
        continue
    
    # ========== PROCESAMIENTO DE IMAGEN PARA DETECCIÓN DE MOVIMIENTO ==========
    
    # 4a. OPERACIÓN: Conversión a escala de grises
    # Simplifica el procesamiento al trabajar con un solo canal de intensidad
    gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # MEJORA PARA CONTEXTOS OSCUROS: Ecualización de histograma
    # Mejora el contraste en imágenes oscuras, haciendo más visible el movimiento
    gray_frame = cv2.equalizeHist(gray_frame)
    
    # 4b. OPERACIÓN: Diferencia absoluta entre imágenes
    # Compara el frame actual con el fondo para detectar cambios (movimiento)
    # Resultado: imagen donde píxeles diferentes tienen valores altos
    diff = cv2.absdiff(gray_frame, background)
    
    # 4c. OPERACIÓN: Umbralización binaria (Thresholding)
    # AJUSTADO: Umbral reducido de 30 a 15 para detectar cambios sutiles en oscuridad
    # Convierte la imagen en blanco y negro: píxeles con diferencia > 15 = blanco (255)
    # Esto separa el movimiento del ruido de fondo
    _, thresh = cv2.threshold(diff, 15, 255, cv2.THRESH_BINARY)
    
    # 4d. OPERACIÓN MORFOLÓGICA: Apertura (Opening = Erosión + Dilatación)
    # Elimina ruido y pequeños píxeles blancos aislados
    # Kernel 3x3: más pequeño para preservar detalles en contextos oscuros
    kernel = np.ones((3, 3), np.uint8)
    opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
    
    # OPERACIÓN MORFOLÓGICA ADICIONAL: Dilatación para unir regiones cercanas
    # Ayuda a detectar mejor objetos en movimiento en condiciones de baja luz
    opening = cv2.dilate(opening, kernel, iterations=2)
    
    # 4e. OPERACIÓN: Detección de contornos
    # Encuentra los bordes de las regiones blancas (objetos en movimiento)
    # RETR_EXTERNAL: solo contornos externos, CHAIN_APPROX_SIMPLE: comprime puntos
    contours, _ = cv2.findContours(opening, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # 4f y 4g. Análisis de contornos y marcado de movimiento
    motion_detected = False
    
    for contour in contours:
        # OPERACIÓN: Cálculo de área del contorno
        # Filtra objetos muy pequeños que podrían ser ruido
        area = cv2.contourArea(contour)
        
        # AJUSTADO: Umbral reducido de 500 a 200 para detectar objetos más pequeños en oscuridad
        if area < 200:  # Umbral de área mínima
            continue
        
        motion_detected = True
        
        # OPERACIÓN: Obtener rectángulo delimitador (bounding box)
        # Encuentra el rectángulo mínimo que contiene el contorno
        x, y, w, h = cv2.boundingRect(contour)
        
        # OPERACIÓN: Dibujo de primitivas geométricas
        # Dibuja rectángulo verde alrededor del objeto en movimiento
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        
        # OPERACIÓN: Inserción de texto en imagen
        # Etiqueta el objeto detectado
        cv2.putText(frame, "Movimiento", (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 255, 0), 2)
    
    # Agregar información del fotograma
    cv2.putText(frame, f"Frame: {frame_number}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.2, (255, 255, 255), 2)
    
    if motion_detected:
        cv2.putText(frame, "MOVIMIENTO DETECTADO", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 0, 255), 2)
    
    # 5. VISUALIZACIÓN EN VENTANA COMBINADA
    if motion_detected:
        print(f"\n¡ALERTA! Movimiento detectado en fotograma {frame_number}")
        print("Video PAUSADO - Presiona ESPACIO para continuar")
        
        # Guardar el frame con movimiento para mostrar en la alerta
        ultimo_frame_alerta = frame.copy()
        
        # Crear y mostrar ventana combinada con alerta
        ventana_alerta = crear_ventana_alerta(frame, frame_number)
        ventana_combinada = crear_ventana_combinada(frame, ventana_alerta, frame_number)
        cv2.imshow('Sistema de Monitoreo - Video y Alertas', ventana_combinada)
        
        # Pausar el video
        video_pausado = True
    else:
        # Mostrar ventana combinada normal (con última alerta si existe)
        if ultimo_frame_alerta is not None:
            ventana_alerta = crear_ventana_alerta(ultimo_frame_alerta, frame_number)
            ventana_combinada = crear_ventana_combinada(frame, ventana_alerta, frame_number)
        else:
            ventana_combinada = crear_ventana_combinada(frame, None, frame_number)
        
        cv2.imshow('Sistema de Monitoreo - Video y Alertas', ventana_combinada)
    
    # Verificar tecla presionada (espera mínima para frames procesados)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        print("\nDetección interrumpida por el usuario")
        break

# 6. FINALIZACIÓN
cap.release()
cv2.destroyAllWindows()
print("Sistema de detección finalizado")