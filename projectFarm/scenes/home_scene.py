
import os
import math
import pygame

from engine.input import obtener_posicion_mouse
from projectFarm.localization import LocalizedFont, translate

from engine.audio import (
    registrar_sonido_efecto,
    reproducir_sonido_interaccion,
    reproducir_sonido_pc,
)
from engine.spritesheet import Spritesheet
from engine.ui import InterfazEstado
from projectFarm.entities import Jugador
from projectFarm.farm import CULTIVOS
from projectFarm.mails import GestorCorreos


class HomeScene:
    DURACION_ANIMACION_SUENO = 1800
    DURACION_FUNDIDO = 800
    DURACION_CARTEL_DIA = 2100
    INTERVALO_FRAME_SUENO = 250
    CORREOS_POR_PAGINA = 5
    INTERVALO_COMPRA_SEMILLAS = 300
    PRECIO_YUYO = 1
    PRECIOS_SEMILLAS = {
        1: 2,
        2: 5,
        3: 7,
        4: 10,
    }

    def __init__(self, game_state, inventario, al_salir_casa, al_avanzar_dia):
        self.name = "Home Scene"
        self.game_state = game_state
        self.gestor_correos = GestorCorreos(game_state)
        self.gestor_correos.actualizar_dia(game_state.dia_actual)
        self.tiempo_animacion_notificacion = pygame.time.get_ticks()
        self.correo_seleccionado = None
        self.correo_traducido = None
        self.lineas_correo = []
        self.pagina_correos = 0
        self.interfaz_estado = InterfazEstado()
        self.jugador = Jugador()
        self.semilla_presionada = None
        self.proxima_compra_semilla = 0
        self.primera_entrada = True
        self.primera_visita = True
        self.al_salir_casa = al_salir_casa
        self.al_avanzar_dia = al_avanzar_dia
        self.tamano_cama = (96, 48)
        self.tamano_salida = (70, 50)
        self.tamano_pc = (50, 70)
        self.cuadrados = [
            pygame.Rect(195, 160, 10, 340),
            pygame.Rect(130, 165, 550, 10),
            pygame.Rect(595, 160, 10, 340),
            pygame.Rect(200, 495, 95, 10),
            pygame.Rect(360, 495, 300, 10),
        ]
        self.colores_cuadrados = [(255, 120, 120), (120, 200, 255), (120, 255, 170), (255, 210, 120), (255, 210, 120)]
        self.fuente = LocalizedFont(None, 24)
        self.fuente_menu_pc = LocalizedFont(None, 24)
        self.text_renderer = None
        self.menu_pc = None
        self.mensaje_pc = None
        self.mensaje_pc_hasta = 0
        self.inventario = inventario
        self.fondo = self._cargar_fondo()
        ruta_sueno = os.path.join(
            os.path.dirname(__file__), "..", "utils", "AstroSleeping.json"
        )
        spritesheet_sueno = Spritesheet(ruta_sueno)
        self.sprites_sueno = [
            pygame.transform.scale(sprite, (48, 60))
            for sprite in spritesheet_sueno.get_animation_frames("default")
        ]
        ruta_musica_sueno = os.path.join(
            os.path.dirname(__file__), "..", "sounds", "SleepSong.wav"
        )
        self.musica_sueno = pygame.mixer.Sound(
            os.path.normpath(ruta_musica_sueno)
        )
        self.sonido_comprar = registrar_sonido_efecto(
            pygame.mixer.Sound(
                os.path.normpath(
                    os.path.join(
                        os.path.dirname(__file__), "..", "sounds", "comprar.wav"
                    )
                )
            )
        )
        self.sonido_vender = registrar_sonido_efecto(
            pygame.mixer.Sound(
                os.path.normpath(
                    os.path.join(
                        os.path.dirname(__file__), "..", "sounds", "vender.wav"
                    )
                )
            )
        )
        self.canal_musica_sueno = None
        self.transicion_sueno_inicio = None
        self.dia_mostrado = None
        self.dia_avanzado_durante_sueno = False
        
        self.mensaje_guardado = None
        self.mensaje_guardado_hasta = 0
        self.mensaje_desmayo = None
        self.mensaje_desmayo_hasta = 0

   

    def _cargar_fondo(self):
        ruta_fondo = os.path.join(
            os.path.dirname(__file__), "..", "assets", "spritesheetInterior1.png"
        )
        try:
            fondo = pygame.image.load(ruta_fondo).convert()
            return pygame.transform.scale(
                fondo,
                (fondo.get_width() * 3, fondo.get_height() * 3),
            )
        except (FileNotFoundError, pygame.error):
            return None

    def obtener_cama(self, limites_pantalla):
        cama = pygame.Rect(0, 0, self.tamano_cama[0], self.tamano_cama[1])
        cama.center = (545,230)
        return cama

    def obtener_area_interaccion_cama(self, limites_pantalla):
        return self.obtener_cama(limites_pantalla).inflate(20, 20)

    def obtener_salida(self, limites_pantalla):
        salida = pygame.Rect(0, 0, *self.tamano_salida)
        salida.center = (330, 520)
        return salida

    def obtener_posicion_entrada(self, limites_pantalla):
        salida = self.obtener_salida(limites_pantalla)
        posicion = self.jugador.rectangulo.copy()
        posicion.midbottom = (salida.centerx, salida.top - 8)
        return posicion

    def obtener_pc(self, limites_pantalla):
        pc = pygame.Rect(0, 0, *self.tamano_pc)
        pc.center = (425, 150)
        return pc

    def preparar_correo_seleccionado(self):
        correo = self.correo_seleccionado

        if correo is None:
            self.correo_traducido = None
            self.lineas_correo = []
            return

        self.correo_traducido = translate(correo["mensaje"])

        ancho_texto = 480 - 48
        lineas = []

        for parrafo in self.correo_traducido.split("\n"):
            if not parrafo:
                lineas.append("")
                continue

            palabras = parrafo.split()
            linea_actual = ""

            for palabra in palabras:
                prueba = (
                    f"{linea_actual} {palabra}"
                    if linea_actual
                    else palabra
                )

                if (
                    self.fuente_menu_pc.size(prueba)[0] > ancho_texto
                    and linea_actual
                ):
                    lineas.append(linea_actual)
                    linea_actual = palabra
                else:
                    linea_actual = prueba

            if linea_actual:
                lineas.append(linea_actual)

            lineas.append("")

        self.lineas_correo = lineas

    def _actualizar_compra_continua(self, limites_pantalla):
        if self.semilla_presionada is None:
            return

        botones = pygame.mouse.get_pressed()

        if not botones[0]:
            self.semilla_presionada = None
            return

        # Comprobar que el cursor siga sobre la misma semilla.
        for accion, rectangulo in self._obtener_rectangulos_opciones_menu_pc(
            limites_pantalla
        ):
            if accion != self.semilla_presionada:
                continue

            if not rectangulo.collidepoint(obtener_posicion_mouse()):
                self.semilla_presionada = None
                return

            break
        else:
            self.semilla_presionada = None
            return

        ahora = pygame.time.get_ticks()

        if ahora >= self.proxima_compra_semilla:
            self._comprar_semilla(self.semilla_presionada)
            self.proxima_compra_semilla = (
                ahora + self.INTERVALO_COMPRA_SEMILLAS
            )

    def vender_zanahorias(self):
        creditos = 0
        for cultivo in CULTIVOS.values():
            atributo_cosecha = cultivo["cosecha"]
            cantidad = getattr(self.game_state, atributo_cosecha)
            creditos += cantidad * cultivo["precio_venta"]
            setattr(self.game_state, atributo_cosecha, 0)
        self.game_state.agregar_creditos(creditos)
        return creditos

    def vender_materiales(self):
        materiales = self.game_state.materiales
        creditos = materiales * 5
        self.game_state.materiales = 0
        self.game_state.agregar_creditos(creditos)
        return creditos

    def vender_yuyos(self):
        cantidad = self.game_state.yuyos_recolectados
        creditos = cantidad * self.PRECIO_YUYO

        if cantidad <= 0:
            return 0

        self.game_state.yuyos_recolectados = 0
        self.game_state.agregar_creditos(creditos)

        return creditos

    def _obtener_semillas_disponibles(self):
        semillas = []
        for tipo_cultivo, cultivo in CULTIVOS.items():
            if tipo_cultivo == 1:
                semillas.append((tipo_cultivo, cultivo))
                continue

            desbloqueo = self.inventario.DESBLOQUEOS_SEMILLAS.get(
                tipo_cultivo
            )
            if desbloqueo is not None and getattr(
                self.game_state, desbloqueo
            ):
                semillas.append((tipo_cultivo, cultivo))
        return semillas

    
    def _obtener_rectangulo_menu_pc(self, limites_pantalla):
        if self.menu_pc == "leer_correo":
            alto_contenido = sum(
                self.fuente_menu_pc.get_linesize()
                + (5 if not linea else 0)
                for linea in self.lineas_correo
            )

            # Espacio para título, remitente, asunto, cuerpo y botón Volver.
            alto = max(360, 140 + alto_contenido + 52 + 16)

        elif self.menu_pc == "correos":
            filas = len(self._obtener_opciones_menu_pc())
            alto = 136 + filas * 44

        elif self.menu_pc == "principal":
            filas = len(self._obtener_opciones_menu_pc())
            alto = 136 + filas * 44

        else:
            filas = len(self._obtener_semillas_disponibles()) + 1
            alto = 136 + filas * 44

        alto = min(alto, limites_pantalla.height - 20)

        return pygame.Rect(
            0,
            0,
            480,
            alto,
        ).move(
            limites_pantalla.centerx - 240,
            limites_pantalla.centery - alto // 2,
        )

    def _obtener_pagina_correos(self):
        correos = self.gestor_correos.obtener_correos()
        cantidad_paginas = max(
            1,
            (
                len(correos) + self.CORREOS_POR_PAGINA - 1
            ) // self.CORREOS_POR_PAGINA,
        )
        self.pagina_correos = min(
            max(self.pagina_correos, 0), cantidad_paginas - 1
        )
        inicio = self.pagina_correos * self.CORREOS_POR_PAGINA
        return (
            correos[inicio : inicio + self.CORREOS_POR_PAGINA],
            cantidad_paginas,
        )


    def _obtener_opciones_menu_pc(self):
        if self.menu_pc == "principal":
            return [
                ("Comprar semillas", "comprar"),
                ("Vender cosechas", "vender"),
                ("Vender materiales (5 cr. c/u)", "vender_materiales"),
                (
                    f"Vender malezas (1 cr. c/u) - "
                    f"Tienes {self.game_state.yuyos_recolectados}",
                    "vender_malezas",
                ),
                (
                    f"Leer correos ({self.gestor_correos.cantidad_no_leidos()})",
                    "correos",
                ),
            ]

        if self.menu_pc == "correos":
            opciones = []
            correos, cantidad_paginas = self._obtener_pagina_correos()

            for correo in correos:
                identificador = correo["id"]

                indicador = (
                    translate("[Nuevo] ")
                    if not self.gestor_correos.esta_leido(identificador)
                    else ""
                )

                opciones.append(
                    (
                        f"{indicador}{correo['asunto']}",
                        f"correo:{identificador}",
                    )
                )

            if not opciones:
                opciones.append(("No tienes correos", "sin_correos"))

            if cantidad_paginas > 1:
                opciones.append(
                    (
                        f"< Anterior     Pagina "
                        f"{self.pagina_correos + 1}/{cantidad_paginas}     "
                        "Siguiente >",
                        "paginar_correos",
                    )
                )

            opciones.append(("Volver", "volver"))
            return opciones

        if self.menu_pc == "leer_correo":
            return [
                ("Volver a la bandeja", "volver_bandeja"),
            ]

        opciones = [
            (
                f"{cultivo['nombre'].capitalize()} - "
                f"{self.PRECIOS_SEMILLAS[tipo]} cr. "
                f"(tienes {getattr(self.game_state, cultivo['semilla'])})",
                tipo,
            )
            for tipo, cultivo in self._obtener_semillas_disponibles()
        ]

        opciones.append(("Volver", "volver"))
        return opciones

    def _obtener_rectangulos_opciones_menu_pc(self, limites_pantalla):
        rect_dialogo = self._obtener_rectangulo_menu_pc(limites_pantalla)
        return [
            (
                accion,
                pygame.Rect(
                    rect_dialogo.left + 24,
                    rect_dialogo.top + 64 + indice * 44,
                    rect_dialogo.width - 48,
                    36,
                ),
            )
            for indice, (_, accion) in enumerate(
                self._obtener_opciones_menu_pc()
            )
        ]

    def _procesar_click_menu_pc(self, posicion, limites_pantalla):
        if self.menu_pc == "leer_correo":
            rect_dialogo = self._obtener_rectangulo_menu_pc(
                limites_pantalla
            )

            rect_volver = pygame.Rect(
                rect_dialogo.left + 24,
                rect_dialogo.bottom - 52,
                rect_dialogo.width - 48,
                36,
            )

            if rect_volver.collidepoint(posicion):
                self.menu_pc = "correos"
                self.correo_seleccionado = None

            return
        for accion, rectangulo in self._obtener_rectangulos_opciones_menu_pc(
            limites_pantalla
        ):
            if not rectangulo.collidepoint(posicion):
                continue

            if accion not in ("comprar", "vender") and not isinstance(
                accion, int
            ):
                reproducir_sonido_pc()

            if accion == "comprar":
                self.menu_pc = "semillas"
                self.mensaje_pc = None

            elif accion == "vender":
                creditos = self.vender_zanahorias()
                if creditos:
                    self.sonido_vender.play()
                self._mostrar_mensaje_pc(
                    f"Cosechas vendidas por {creditos} créditos."
                    if creditos
                    else "No tienes cosechas para vender."
                )
                self.menu_pc = None

            elif accion == "vender_materiales":
                creditos = self.vender_materiales()
                if creditos:
                    self.sonido_vender.play()
                self._mostrar_mensaje_pc(
                    f"Materiales vendidos por {creditos} créditos."
                    if creditos
                    else "No tienes materiales para vender."
                )
                self.menu_pc = None

            elif accion == "vender_malezas":
                cantidad = self.game_state.yuyos_recolectados
                creditos = self.vender_yuyos()

                if creditos:
                    self.sonido_vender.play()

                self._mostrar_mensaje_pc(
                    f"Vendiste {cantidad} malezas por {creditos} créditos."
                    if cantidad > 0
                    else "No tienes maleza para vender."
                )
                self.menu_pc = None

            elif accion == "correos":
                self.menu_pc = "correos"
                self.pagina_correos = 0
                self.mensaje_pc = None

            elif isinstance(accion, str) and accion.startswith("correo:"):
                identificador = accion.split(":", 1)[1]

                self.correo_seleccionado = next(
                    (
                        correo
                        for correo in self.gestor_correos.obtener_correos()
                        if correo["id"] == identificador
                    ),
                    None,
                )

                if self.correo_seleccionado is not None:
                    self.gestor_correos.marcar_leido(identificador)
                    self.preparar_correo_seleccionado()
                    self.menu_pc = "leer_correo"

            elif accion == "paginar_correos":
                ancho_seccion = rectangulo.width // 3
                if posicion[0] < rectangulo.left + ancho_seccion:
                    self.pagina_correos = max(self.pagina_correos - 1, 0)
                elif posicion[0] >= rectangulo.left + 2 * ancho_seccion:
                    self.pagina_correos += 1
                    self._obtener_pagina_correos()

            elif accion == "volver_bandeja":
                self.menu_pc = "correos"
                self.correo_seleccionado = None

            elif accion == "sin_correos":
                pass

            elif accion == "volver":
                if self.menu_pc == "semillas":
                    self.menu_pc = "principal"
                elif self.menu_pc == "correos":
                    self.menu_pc = "principal"

                self.mensaje_pc = None

            else:
                if isinstance(accion, int):
                    self.semilla_presionada = accion
                    self._comprar_semilla(accion)
                    self.proxima_compra_semilla = (
                        pygame.time.get_ticks() + self.INTERVALO_COMPRA_SEMILLAS
                    )
            return

    def dibujar_notificacion_pc(self, pantalla, pc):
        if self.gestor_correos.cantidad_no_leidos() <= 0:
            return

        tiempo = pygame.time.get_ticks() - self.tiempo_animacion_notificacion

        # Animación de escala.
        escala = 1.0 + math.sin(tiempo / 250) * 0.18

        # Pequeño movimiento vertical.
        desplazamiento_y = math.sin(tiempo / 400) * 4

        tamano_base = 32
        tamano = round(tamano_base * escala)

        fuente = pygame.font.Font(None, tamano + 12)
        superficie = fuente.render("!", False, (255, 220, 70))

        # Contorno oscuro para mejorar la visibilidad.
        contorno = fuente.render("!", False, (60, 35, 15))

        rect = superficie.get_rect(
            midbottom=(
                pc.centerx,
                pc.top + 30 + desplazamiento_y,
            )
        )

        # Dibujar contorno.
        for dx, dy in (
            (-2, 0),
            (2, 0),
            (0, -2),
            (0, 2),
        ):
            pantalla.blit(contorno, rect.move(dx, dy))

        pantalla.blit(superficie, rect)

    def _comprar_semilla(self, tipo_cultivo):
        cultivo = CULTIVOS[tipo_cultivo]
        if tipo_cultivo != 1:
            desbloqueo = self.inventario.DESBLOQUEOS_SEMILLAS.get(
                tipo_cultivo
            )
            if desbloqueo is None or not getattr(
                self.game_state, desbloqueo
            ):
                self.mensaje_pc = "Esa semilla todavía está bloqueada."
                return

        precio = self.PRECIOS_SEMILLAS[tipo_cultivo]
        atributo_semilla = cultivo["semilla"]
        cantidad_semillas = getattr(self.game_state, atributo_semilla)
        if cantidad_semillas >= self.inventario.LIMITE_SEMILLAS:
            self._mostrar_mensaje_pc(
                f"No puedes llevar más de "
                f"{self.inventario.LIMITE_SEMILLAS} semillas de este tipo."
            )
            return

        if self.game_state.creditos < precio:
            self._mostrar_mensaje_pc("No tienes créditos suficientes.")
            return

        self.game_state.creditos -= precio
        setattr(
            self.game_state,
            atributo_semilla,
            cantidad_semillas + 1,
        )
        self.sonido_comprar.play()
        self._mostrar_mensaje_pc(
            f"Compraste una semilla de {cultivo['nombre']} por "
            f"{precio} créditos."
        )

    def _mostrar_mensaje_pc(self, mensaje):
        self.mensaje_pc = mensaje
        self.mensaje_pc_hasta = pygame.time.get_ticks() + 4000

    def dibujar_menu_pc(self, pantalla):
        limites_pantalla = pantalla.get_rect()
        rect_dialogo = self._obtener_rectangulo_menu_pc(limites_pantalla)
        pygame.draw.rect(pantalla, (0, 0, 0), rect_dialogo)
        pygame.draw.rect(pantalla, (255, 255, 255), rect_dialogo, 2)

        if self.menu_pc == "principal":
            titulo = "Terminal de la colonia"
        elif self.menu_pc == "semillas":
            titulo = "Comprar semillas"
        elif self.menu_pc == "correos":
            titulo = "Bandeja de entrada"
        else:
            titulo = "Correo"
        self.text_renderer.dibujar_texto(
            self.fuente,
            titulo,
            True,
            (255, 255, 255),
            (rect_dialogo.centerx, rect_dialogo.top + 30),
            ancla="center",
        )
        if self.menu_pc == "leer_correo":
            self.dibujar_correo_seleccionado(
                pantalla,
                rect_dialogo,
            )

            rect_volver = pygame.Rect(
                rect_dialogo.left + 24,
                rect_dialogo.bottom - 52,
                rect_dialogo.width - 48,
                36,
            )

            pygame.draw.rect(
                pantalla,
                (30, 35, 45),
                rect_volver,
            )
            pygame.draw.rect(
                pantalla,
                (220, 220, 220),
                rect_volver,
                1,
            )

            self.text_renderer.dibujar_texto(
                self.fuente_menu_pc,
                "Volver a la bandeja",
                True,
                (255, 255, 255),
                rect_volver.center,
                ancla="center",
            )

            return

        opciones = self._obtener_opciones_menu_pc()
        rectangulos = self._obtener_rectangulos_opciones_menu_pc(
            limites_pantalla
        )
        for (etiqueta, accion), (_, rectangulo) in zip(opciones, rectangulos):
            color = (
                (55, 55, 55)
                if rectangulo.collidepoint(obtener_posicion_mouse())
                else (30, 35, 45)
            )
            pygame.draw.rect(pantalla, color, rectangulo)
            pygame.draw.rect(pantalla, (220, 220, 220), rectangulo, 1)
            if self.menu_pc == "correos" and accion == "paginar_correos":
                _, cantidad_paginas = self._obtener_pagina_correos()
                etiquetas_paginacion = (
                    ("< Anterior", self.pagina_correos > 0),
                    (
                        f"Página {self.pagina_correos + 1}/{cantidad_paginas}",
                        True,
                    ),
                    (
                        "Siguiente >",
                        self.pagina_correos < cantidad_paginas - 1,
                    ),
                )
                for indice, (texto, habilitado) in enumerate(
                    etiquetas_paginacion
                ):
                    ancho_seccion = rectangulo.width // 3
                    rect_seccion = pygame.Rect(
                        rectangulo.left + indice * ancho_seccion,
                        rectangulo.top,
                        ancho_seccion
                        if indice < 2
                        else rectangulo.right
                        - (rectangulo.left + indice * ancho_seccion),
                        rectangulo.height,
                    )
                    self.text_renderer.dibujar_texto(
                        self.fuente_menu_pc,
                        texto,
                        True,
                        (255, 255, 255) if habilitado else (130, 130, 130),
                        rect_seccion.center,
                        ancla="center",
                    )
                continue

            self.text_renderer.dibujar_texto(
                self.fuente_menu_pc,
                etiqueta,
                True,
                (255, 255, 255),
                rectangulo.center,
                ancla="center",
            )

        self.text_renderer.dibujar_texto(
            self.fuente_menu_pc,
            "Esc: cerrar / volver",
            True,
            (190, 190, 190),
            (rect_dialogo.centerx, rect_dialogo.bottom - 8),
            ancla="midbottom",
        )

        if (
            self.mensaje_pc is not None
            and pygame.time.get_ticks() < self.mensaje_pc_hasta
        ):
            self.text_renderer.dibujar_texto(
                self.fuente_menu_pc,
                self.mensaje_pc,
                True,
                (255, 235, 150),
                (rect_dialogo.centerx, rect_dialogo.bottom - 38),
                ancla="midbottom",
            )

    def dibujar_correo_seleccionado(self, pantalla, rect_dialogo):
        correo = self.correo_seleccionado

        if correo is None:
            return

        color_texto = (255, 255, 255)
        margen = 24

        self.text_renderer.dibujar_texto(
            self.fuente_menu_pc,
            f"De: {translate(correo['remitente'])}",
            True,
            (180, 210, 255),
            (rect_dialogo.left + margen, rect_dialogo.top + 65),
        )

        self.text_renderer.dibujar_texto(
            self.fuente_menu_pc,
            translate(correo["asunto"]),
            True,
            color_texto,
            (rect_dialogo.left + margen, rect_dialogo.top + 95),
        )

        pygame.draw.line(
            pantalla,
            (100, 100, 100),
            (rect_dialogo.left + margen, rect_dialogo.top + 125),
            (rect_dialogo.right - margen, rect_dialogo.top + 125),
        )

        
        y = rect_dialogo.top + 140
        alto_linea = self.fuente_menu_pc.get_linesize()

        # Área disponible para el cuerpo del correo.
        area_texto = pygame.Rect(
            rect_dialogo.left + margen,
            y,
            rect_dialogo.width - margen * 2,
            max(0, rect_dialogo.bottom - 52 - y - 8),
        )

        clip_anterior = pantalla.get_clip()
        pantalla.set_clip(area_texto)

        for linea in self.lineas_correo:
            if linea:
                self.text_renderer.dibujar_texto(
                    self.fuente_menu_pc,
                    linea,
                    True,
                    color_texto,
                    (rect_dialogo.left + margen, y),
                )

            y += alto_linea

            if not linea:
                y += 5

        pantalla.set_clip(clip_anterior)


    def dibujar_mensaje_pc(self, pantalla):
        superficie = self.fuente.render(
            self.mensaje_pc, True, (255, 255, 255)
        )
        cuadro = superficie.get_rect(
            midtop=(pantalla.get_width() // 2, 64)
        ).inflate(24, 16)

        pygame.draw.rect(pantalla, (0, 0, 0), cuadro)
        pygame.draw.rect(pantalla, (255, 255, 255), cuadro, 2)

        self.text_renderer.dibujar_texto(
            self.fuente,
            self.mensaje_pc,
            True,
            (255, 255, 255),
            cuadro.center,
            ancla="center",
        )

    @property
    def duracion_transicion_sueno(self):
        return (
            self.DURACION_ANIMACION_SUENO
            + self.DURACION_FUNDIDO * 2
            + self.DURACION_CARTEL_DIA
        )

    def iniciar_sueno(self):
        self.transicion_sueno_inicio = pygame.time.get_ticks()
        self.dia_avanzado_durante_sueno = False
        self.canal_musica_sueno = self.musica_sueno.play()

    def actualizar_sueno(self):
        inicio_sueno = self.transicion_sueno_inicio
        if inicio_sueno is None:
            return
        tiempo_transcurrido = pygame.time.get_ticks() - inicio_sueno
        inicio_cartel_dia = (
            self.DURACION_ANIMACION_SUENO + self.DURACION_FUNDIDO
        )
        if (
            tiempo_transcurrido >= inicio_cartel_dia
            and not self.dia_avanzado_durante_sueno
        ):
            self.mensaje_guardado = self.al_avanzar_dia()
            self.gestor_correos.actualizar_dia(
            self.game_state.dia_actual
            )
            self.mensaje_guardado_hasta = pygame.time.get_ticks() + 5000
            self.dia_mostrado = self.game_state.dia_actual
            self.dia_avanzado_durante_sueno = True

        if tiempo_transcurrido >= self.duracion_transicion_sueno:
            if self.canal_musica_sueno is not None:
                self.canal_musica_sueno.stop()
            self.canal_musica_sueno = None
            self.transicion_sueno_inicio = None

    def update(self, teclas, limites_pantalla, eventos=()):
        if self.transicion_sueno_inicio is not None:
            self.actualizar_sueno()
            return

        if self.menu_pc is not None:
            self._actualizar_compra_continua(limites_pantalla)
            for evento in eventos:
                if (
                    evento.type == pygame.KEYDOWN
                    and evento.key == pygame.K_ESCAPE
                ):
                    if self.menu_pc == "semillas":
                        self.menu_pc = "principal"
                        self.mensaje_pc = None

                    elif self.menu_pc == "correos":
                        self.menu_pc = "principal"
                        self.mensaje_pc = None

                    elif self.menu_pc == "leer_correo":
                        self.menu_pc = "correos"
                        self.correo_seleccionado = None

                    else:
                        self.menu_pc = None

                    return
                if (
                    evento.type == pygame.MOUSEBUTTONUP
                    and evento.button == 1
                ):
                    self.semilla_presionada = None
                    continue
                if (
                    evento.type == pygame.MOUSEBUTTONDOWN
                    and evento.button == 1
                ):
                    self._procesar_click_menu_pc(
                        evento.pos, limites_pantalla
                    )
                    return
            return

        

        if self.primera_entrada:
            if self.primera_visita:
                self.jugador.rectangulo.center = (
                    limites_pantalla.centerx,
                    limites_pantalla.centery + 30,
                )
                self.primera_visita = False
            else:
                self.jugador.rectangulo = self.obtener_posicion_entrada(
                    limites_pantalla
                )

            self.primera_entrada = False

        # Movimiento del jugador: se ejecuta en cada actualización.
        rect_previo = self.jugador.rectangulo.copy()
        self.jugador.actualizar(teclas)
        self.jugador.rectangulo.clamp_ip(limites_pantalla)

        cama = self.obtener_cama(limites_pantalla)

        for cuadrado in [*self.cuadrados, cama]:
            if self.jugador.rectangulo.colliderect(cuadrado):
                self.jugador.rectangulo = rect_previo
                break
            self.jugador.rectangulo.clamp_ip(limites_pantalla)

            cama = self.obtener_cama(limites_pantalla)

            for cuadrado in [*self.cuadrados, cama]:
                if self.jugador.rectangulo.colliderect(cuadrado):
                    self.jugador.rectangulo = rect_previo
                    break
        salida = self.obtener_salida(limites_pantalla)
        if self.jugador.rectangulo.colliderect(salida):
            self.primera_entrada = True
            self.al_salir_casa()
            return
        
        area_interaccion_cama = self.obtener_area_interaccion_cama(
            limites_pantalla
        )
        for evento in eventos:
            if evento.type != pygame.KEYDOWN:
                continue
            if evento.key != pygame.K_e:
                continue
            if self.jugador.rectangulo.colliderect(area_interaccion_cama):
                reproducir_sonido_interaccion()
                self.iniciar_sueno()

            elif self.jugador.rectangulo.colliderect(
                self.obtener_pc(limites_pantalla)
            ):
                reproducir_sonido_pc()
                self.menu_pc = "principal"
                self.mensaje_pc = None
        
    def draw(self, pantalla):
        pantalla.fill((0, 0, 0))
        limites_pantalla = pantalla.get_rect()
        if self.fondo is not None:
            pantalla.blit(self.fondo, self.fondo.get_rect(center=limites_pantalla.center))
        else:
            pantalla.fill((99, 60, 58))

        #for i, cuadrado in enumerate(self.cuadrados):
            #pygame.draw.rect(pantalla, self.colores_cuadrados[i], cuadrado)
            #pygame.draw.rect(pantalla, (30, 30, 30), cuadrado, 2)

        self.interfaz_estado.dibujar(pantalla, self.game_state)
        
        salida = self.obtener_salida(limites_pantalla)
        #pygame.draw.rect(pantalla, (120, 255, 120), salida)
        pc = self.obtener_pc(limites_pantalla)
        #pygame.draw.rect(pantalla, (95, 125, 135), pc)
        #pygame.draw.rect(pantalla, (60, 45, 30), pc, 3)
        self.dibujar_notificacion_pc(pantalla, pc)

        
        if self.transicion_sueno_inicio is None:
            self.jugador.dibujar(pantalla)
        else:
            tiempo_transcurrido = (
                pygame.time.get_ticks() - self.transicion_sueno_inicio
            )
            if tiempo_transcurrido < (
                self.DURACION_ANIMACION_SUENO + self.DURACION_FUNDIDO
            ):
                indice_sprite = (
                    tiempo_transcurrido // self.INTERVALO_FRAME_SUENO
                ) % len(self.sprites_sueno)
                sprite_sueno = self.sprites_sueno[indice_sprite]
                cama = self.obtener_cama(limites_pantalla)
                pantalla.blit(
                    sprite_sueno,
                    sprite_sueno.get_rect(
                        center=(cama.centerx - 10, cama.centery - 25)
                    ),
                )
        if self.transicion_sueno_inicio is None:
            if self.menu_pc is not None:
                self.dibujar_menu_pc(pantalla)
            elif self.mensaje_pc is not None and pygame.time.get_ticks() < self.mensaje_pc_hasta:
                self.dibujar_mensaje_pc(pantalla)
            elif self.jugador.rectangulo.colliderect(
                self.obtener_area_interaccion_cama(limites_pantalla)
            ):
                self.text_renderer.dibujar_texto(
                    self.fuente,
                    "E: avanzar día",
                    True,
                    (255, 255, 255),
                    (pantalla.get_width() // 2, 20),
                    ancla="midtop",
                )
            elif self.jugador.rectangulo.colliderect(salida):
                self.text_renderer.dibujar_texto(
                    self.fuente,
                    "Salida automatica",
                    True,
                    (255, 255, 255),
                    (pantalla.get_width() // 2, 20),
                    ancla="midtop",
                )
            elif self.jugador.rectangulo.colliderect(pc):
                self.text_renderer.dibujar_texto(
                    self.fuente,
                    "E: interactuar con la PC",
                    True,
                    (255, 255, 255),
                    (pantalla.get_width() // 2, 30),
                    ancla="midtop",
                )
        
        self.inventario.dibujar(pantalla, self.game_state)
        if (
            self.mensaje_desmayo is not None
            and pygame.time.get_ticks() < self.mensaje_desmayo_hasta
        ):
            lineas_mensaje = (
                "Por desmayarte, la agencia te descontó el 10%",
                "de los créditos que poseías.",
            )
            alturas = [
                self.fuente_menu_pc.get_linesize()
                for _ in lineas_mensaje
            ]

            cuadro = pygame.Rect(
                0,
                0,
                max(
                    self.fuente_menu_pc.size(linea)[0]
                    for linea in lineas_mensaje
                ) + 32,
                sum(alturas) + 24,
            )
            cuadro.midtop = (pantalla.get_width() // 2, 88)

            pygame.draw.rect(pantalla, (0, 0, 0), cuadro)
            pygame.draw.rect(pantalla, (255, 255, 255), cuadro, 2)

            for indice, linea in enumerate(lineas_mensaje):
                self.text_renderer.dibujar_texto(
                    self.fuente_menu_pc,
                    linea,
                    True,
                    (255, 255, 255),
                    (
                        cuadro.centerx,
                        cuadro.top + 8 + indice * alturas[indice],
                    ),
                    ancla="midtop",
                )
        if (
            self.mensaje_guardado is not None
            and pygame.time.get_ticks() < self.mensaje_guardado_hasta
        ):
            color = (
                (255, 180, 140)
                if "no se pudo guardar" in self.mensaje_guardado.lower()
                else (255, 255, 255)
            )
            self.text_renderer.dibujar_texto(
                self.fuente,
                self.mensaje_guardado,
                True,
                color,
                (pantalla.get_width() // 2, 52),
                ancla="midtop",
            )

    def dibujar_transicion_sueno(self, pantalla, escala, desplazamiento):
        inicio_sueno = self.transicion_sueno_inicio
        if inicio_sueno is None:
            return

        tiempo_transcurrido = pygame.time.get_ticks() - inicio_sueno
        inicio_fundido = self.DURACION_ANIMACION_SUENO
        inicio_cartel_dia = inicio_fundido + self.DURACION_FUNDIDO
        inicio_fundido_entrada = inicio_cartel_dia + self.DURACION_CARTEL_DIA

        if tiempo_transcurrido < inicio_fundido:
            return

        if tiempo_transcurrido < inicio_cartel_dia:
            progreso = (
                tiempo_transcurrido - inicio_fundido
            ) / self.DURACION_FUNDIDO
            opacidad = round(255 * progreso)
        elif tiempo_transcurrido < inicio_fundido_entrada:
            opacidad = 255
        else:
            progreso = min(
                1,
                (tiempo_transcurrido - inicio_fundido_entrada)
                / self.DURACION_FUNDIDO,
            )
            opacidad = round(255 * (1 - progreso))

        capa_negra = pygame.Surface(pantalla.get_size(), pygame.SRCALPHA)
        capa_negra.fill((0, 0, 0, opacidad))

        pantalla.blit(capa_negra, desplazamiento)

        if tiempo_transcurrido >= inicio_cartel_dia:
            superficie_dia = self.fuente.render_scaled(
                f"DÍA {self.dia_mostrado}",
                escala,
                True,
                (255, 255, 255),
            )

            if tiempo_transcurrido >= inicio_fundido_entrada:
                superficie_dia.set_alpha(opacidad)

            rect = superficie_dia.get_rect(
                center=(
                    desplazamiento[0] + round(400 * escala),
                    desplazamiento[1] + round(300 * escala),
                )
            )
            pantalla.blit(superficie_dia, rect)