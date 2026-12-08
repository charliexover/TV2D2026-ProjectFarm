import os

import pygame

from projectFarm.localization import LocalizedFont
import math

class Inventario:
	LIMITE_SEMILLAS = 99
	SLOT_MANO = 0
	SLOT_REGADERA = 1
	SLOT_MARTILLO = 2
	SLOT_LINTERNA = 3
	SLOT_MATE = 4
	SLOT_SEMILLA_ZANAHORIA = 5
	SLOTS_SEMILLAS = {
		SLOT_SEMILLA_ZANAHORIA: 1,
		6: 2,
		7: 3,
		8: 4,
	}
	DESBLOQUEOS_SEMILLAS = {
		2: "semillaPapaDesbloqueada",
		3: "semillaTomateDesbloqueada",
		4: "semillaRepolloDesbloqueada",
	}

	def __init__(self, cantidad_casillas=9, tamano_casilla=45, separacion=5, separacion_grupo=12, margen_inferior=0):
		self.cantidad_casillas = cantidad_casillas
		self.tamano_casilla = tamano_casilla
		self.separacion = separacion
		self.separacion_grupo = separacion_grupo
		self.margen_inferior = margen_inferior
		self.fuente_cantidad = LocalizedFont(None, 18)
		self.oscurecer_hotbar = False
		self.slot_seleccionado = 0
		ruta_fondo_inventario = os.path.join(
			os.path.dirname(__file__),
			"..",
			"projectFarm",
			"assets",
			"Inventory.png",
		)
		fondo_inventario = pygame.image.load(
			os.path.normpath(ruta_fondo_inventario)
		).convert_alpha()
		recorte_fondo = fondo_inventario.get_bounding_rect()
		self.fondo_inventario = fondo_inventario.subsurface(recorte_fondo).copy()
		ruta_mano = os.path.join(
			os.path.dirname(__file__), "..", "projectFarm", "assets", "handIcon.png"
		)
		self.sprite_mano = pygame.transform.scale(
			pygame.image.load(ruta_mano).convert_alpha(), (40, 40)
		)
		ruta_mano_reforzada = os.path.join(
			os.path.dirname(__file__),
			"..",
			"projectFarm",
			"assets",
			"handIcon2.png",
		)
		self.sprite_mano_reforzada = pygame.transform.scale(
			pygame.image.load(ruta_mano_reforzada).convert_alpha(), (40, 40)
		)
		ruta_assets = os.path.normpath(
			os.path.join(os.path.dirname(__file__), "..", "projectFarm", "assets")
		)
		self.sprites_semillas = {
			1: self._cargar_sprite_inventario(
				ruta_assets, "zanahoriaPack.png"
			),
			2: self._cargar_sprite_inventario(ruta_assets, "papaPack.png"),
			3: self._cargar_sprite_inventario(ruta_assets, "tomatePack.png"),
			4: self._cargar_sprite_inventario(
				ruta_assets, "repolloPack.png"
			),
		}
		self.sprite_regadera = self._cargar_sprite_inventario(
			ruta_assets, "regadera.png"
		)
		self.sprite_regadera_mejorada = self._cargar_sprite_inventario(
			ruta_assets, "regaderaMejorada.png"
		)
		self.sprite_mate = self._cargar_sprite_inventario(
			ruta_assets, "mate.png"
		)
		self.sprites_herramientas = {
			self.SLOT_MARTILLO: self._cargar_sprite_inventario(
				ruta_assets, "martillo.png"
			),
			self.SLOT_LINTERNA: self._cargar_sprite_inventario(
				ruta_assets, "linterna.png"
			),
		}

	@staticmethod
	def _cargar_sprite_inventario(ruta_assets, nombre_archivo):
		ruta_sprite = os.path.join(ruta_assets, nombre_archivo)
		sprite = pygame.image.load(ruta_sprite).convert_alpha()
		return pygame.transform.scale(sprite, (36, 36))

	def obtener_rectangulos(self, ancho_pantalla, alto_pantalla):
		cortes = [corte for corte in (1, 5) if corte < self.cantidad_casillas]
		ancho_total = (
			self.cantidad_casillas * self.tamano_casilla
			+ (self.cantidad_casillas - 1) * self.separacion
			+ len(cortes) * self.separacion_grupo
		)
		inicio_x = (ancho_pantalla - ancho_total) // 2
		y = alto_pantalla - self.tamano_casilla - self.margen_inferior
		return [
			pygame.Rect(
				inicio_x
				+ indice * (self.tamano_casilla + self.separacion)
				+ sum(self.separacion_grupo for corte in cortes if indice >= corte),
				y,
				self.tamano_casilla,
				self.tamano_casilla,
			)
			for indice in range(self.cantidad_casillas)
		]

	def seleccionar_slot(self, posicion, ancho_pantalla, alto_pantalla):
		for indice, casilla in enumerate(
			self.obtener_rectangulos(ancho_pantalla, alto_pantalla)
		):
			if casilla.collidepoint(posicion):
				self.slot_seleccionado = indice
				return True
		return False

	def dibujar_fondo_seleccionado(self, pantalla, casilla):
		color_superior = (250, 229, 159)
		color_inferior = (218, 181, 91)
		for desplazamiento in range(casilla.height):
			progreso = desplazamiento / max(casilla.height - 1, 1)
			color = tuple(
				round(superior + (inferior - superior) * progreso)
				for superior, inferior in zip(color_superior, color_inferior)
			)
			pygame.draw.line(
				pantalla,
				color,
				(casilla.left, casilla.top + desplazamiento),
				(casilla.right - 1, casilla.top + desplazamiento),
			)

	def dibujar(self, pantalla, game_state):
		casillas = self.obtener_rectangulos(pantalla.get_width(), pantalla.get_height())
		if casillas:
			contenedor_casillas = casillas[0].unionall(casillas[1:])
			fondo_rect = contenedor_casillas.inflate(24, 16)
			fondo = pygame.transform.scale(
				self.fondo_inventario, fondo_rect.size
			)
			pantalla.blit(fondo, fondo_rect)

		for indice, casilla in enumerate(casillas):
			if indice == self.slot_seleccionado:
				self.dibujar_fondo_seleccionado(pantalla, casilla)
				pygame.draw.rect(pantalla, (112, 79, 29), casilla, 3)
			else:
				pygame.draw.rect(pantalla, (232, 232, 215), casilla)
				pygame.draw.rect(pantalla, (60, 65, 48), casilla, 2)

			if self.text_renderer is not None:
				posicion_numero = (casilla.left + 3, casilla.top + 1)

				# Sombra del número.
				self.text_renderer.dibujar_texto(
					self.fuente_cantidad,
					str(indice + 1),
					True,
					(25, 25, 20),
					(posicion_numero[0] + 1, posicion_numero[1] + 1),
				)

				# Número principal.
				self.text_renderer.dibujar_texto(
					self.fuente_cantidad,
					str(indice + 1),
					True,
					(255, 255, 255),
					posicion_numero,
				)

			if indice == self.SLOT_MANO:
				sprite_mano = (
					self.sprite_mano_reforzada
					if game_state.guanteReforzado
					else self.sprite_mano
				)
				pantalla.blit(
					sprite_mano,
					sprite_mano.get_rect(center=casilla.center),
				)
			elif indice in self.SLOTS_SEMILLAS:
				tipo_cultivo = self.SLOTS_SEMILLAS[indice]
				semilla = (
					"semilla_zanahoria",
					"semilla_papa",
					"semilla_tomate",
					"semilla_repollo",
				)[tipo_cultivo - 1]
				cantidad_semillas = getattr(game_state, semilla)
				desbloqueo = self.DESBLOQUEOS_SEMILLAS.get(tipo_cultivo)
				if desbloqueo is not None and not getattr(
					game_state, desbloqueo
				):
					continue
				sprite_semilla = self.sprites_semillas[tipo_cultivo]
				pantalla.blit(
					sprite_semilla,
					sprite_semilla.get_rect(center=casilla.center),
				)
				if self.text_renderer is not None:
					posicion_cantidad = (
						casilla.right - 2,
						casilla.bottom - 2,
					)

					# Sombra de la cantidad.
					self.text_renderer.dibujar_texto(
						self.fuente_cantidad,
						str(cantidad_semillas),
						True,
						(25, 25, 20),
						(posicion_cantidad[0] + 1, posicion_cantidad[1] + 1),
						ancla="bottomright",
					)

					# Cantidad principal.
					self.text_renderer.dibujar_texto(
						self.fuente_cantidad,
						str(cantidad_semillas),
						True,
						(255, 220, 40),
						posicion_cantidad,
						ancla="bottomright",
					)
			elif indice == self.SLOT_REGADERA:
				sprite_regadera = (
					self.sprite_regadera_mejorada
					if game_state.mejorRegaderaComprada
					else self.sprite_regadera
				)
				pantalla.blit(
					sprite_regadera,
					sprite_regadera.get_rect(center=casilla.center),
				)
			elif indice in self.sprites_herramientas:
				estado_compra = (
					"martilloComprado"
					if indice == self.SLOT_MARTILLO
					else "linternaComprada"
				)
				if getattr(game_state, estado_compra):
					sprite_herramienta = self.sprites_herramientas[indice]
					pantalla.blit(
						sprite_herramienta,
						sprite_herramienta.get_rect(
							center=casilla.center
						),
					)
			elif indice == self.SLOT_MATE and game_state.mateRecolectado:
				pantalla.blit(
					self.sprite_mate,
					self.sprite_mate.get_rect(center=casilla.center),
				)


class InterfazEstado:
	def __init__(self):
		self.tiempo_animacion_danger = 0
		self.escala_danger = 1.0
		self.mostrar_inventario = False
		ruta_reloj = os.path.join(
			os.path.dirname(__file__), "..", "projectFarm", "assets", "reloj.png"
		)
		self.sprite_reloj = pygame.transform.scale(
			pygame.image.load(ruta_reloj).convert_alpha(), (24, 24)
		)
		ruta_estrella = os.path.join(
			os.path.dirname(__file__),
			"..",
			"projectFarm",
			"assets",
			"starSpriteOFF.png",
		)
		self.sprite_estrella = pygame.transform.scale(
			pygame.image.load(ruta_estrella).convert_alpha(), (12, 12)
		)
		ruta_estrella_encendida = os.path.join(
			os.path.dirname(__file__),
			"..",
			"projectFarm",
			"assets",
			"starSpriteON.png",
		)
		self.sprite_estrella_encendida = pygame.transform.scale(
			pygame.image.load(ruta_estrella_encendida).convert_alpha(), (12, 12)
		)
		self.fuente = LocalizedFont(None, 28)
		self.fuente_ayuda = LocalizedFont(None, 22)
		ruta_zanahoria = os.path.join(
					os.path.dirname(__file__), "..", "projectFarm", "assets", "zanahoriaIcon.png"
				)
		self.sprite_zanahoria = pygame.transform.scale(
			pygame.image.load(ruta_zanahoria).convert_alpha(), (24, 24)
		)
		self.sprites_cosechas = {
			"papas_cosechadas": self._cargar_icono_cosecha("PapaIcon.png"),
			"tomates_cosechadas": self._cargar_icono_cosecha("TomateIcon.png"),
			"repollos_cosechadas": self._cargar_icono_cosecha("RepolloIcon.png"),
		}
		ruta_creditos = os.path.join(
			os.path.dirname(__file__), "..", "projectFarm", "assets", "creditosIcon.png"
		)
		self.sprite_creditos = pygame.transform.scale(
			pygame.image.load(ruta_creditos).convert_alpha(), (24, 24)
		)
		ruta_materiales = os.path.join(
			os.path.dirname(__file__), "..", "projectFarm", "assets", "materialesIcon.png"
		)
		self.sprite_materiales = pygame.transform.scale(
			pygame.image.load(ruta_materiales).convert_alpha(), (24, 24)
		)
		ruta_chatarra = os.path.join(
			os.path.dirname(__file__), "..", "projectFarm", "assets", "chatarraIcon.png"
		)
		self.sprite_chatarra = pygame.transform.scale(
			pygame.image.load(ruta_chatarra).convert_alpha(), (24, 24)
		)
		ruta_oxigeno = os.path.join(
			os.path.dirname(__file__), "..", "projectFarm", "assets", "oxigenoIcon.png"
		)
		self.sprite_oxigeno = pygame.transform.scale(
			pygame.image.load(ruta_oxigeno).convert_alpha(), (24, 24)
		)
		ruta_hud_oxigeno = os.path.join(
			os.path.dirname(__file__),
			"..",
			"projectFarm",
			"assets",
			"hudOxigeno.png",
		)

		self.sprite_hud_oxigeno = pygame.transform.scale(
			pygame.image.load(ruta_hud_oxigeno).convert_alpha(),
			(135, 135),
		)

		ruta_safe = os.path.join(
			os.path.dirname(__file__),
			"..",
			"projectFarm",
			"assets",
			"statusSafe.png",
		)

		ruta_danger = os.path.join(
			os.path.dirname(__file__),
			"..",
			"projectFarm",
			"assets",
			"statusDanger.png",
		)

		self.sprite_safe = pygame.transform.scale_by(
			pygame.image.load(ruta_safe).convert_alpha(),
			3,
		)

		self.sprite_danger = pygame.transform.scale_by(
			pygame.image.load(ruta_danger).convert_alpha(),
			3,
		)

		ruta_fondo = os.path.join(
			os.path.dirname(__file__),
			"..",
			"projectFarm",
			"assets",
			"inventoryHud.png",
		)

		self.sprite_fondo_inventario = pygame.transform.scale(
			pygame.image.load(ruta_fondo).convert_alpha(),
			(320, 310),
		)

	def dibujar_estado_reciclaje(self, pantalla, game_state, ventana_recursos):
		ancho = 260
		alto = 230
		separacion = 12

		ventana = pygame.Rect(
			ventana_recursos.left - ancho - separacion,
			ventana_recursos.centery - alto // 2,
			ancho,
			alto,
		)

		# Fondo temporal mientras no tengamos la imagen.
		pygame.draw.rect(
			pantalla,
			(35, 43, 48),
			ventana,
		)

		pygame.draw.rect(
			pantalla,
			(190, 180, 140),
			ventana,
			2,
		)

		if self.text_renderer is not None:
			self.text_renderer.dibujar_texto(
				self.fuente,
				"RECICLAJE",
				True,
				(255, 255, 255),
				(ventana.x + 15, ventana.y + 12),
			)

		# Aquí agregaremos el estado del reciclaje.

	def _cargar_icono_cosecha(self, nombre_archivo):
				ruta_icono = os.path.join(
					os.path.dirname(__file__), "..", "projectFarm", "assets", nombre_archivo
				)
				return pygame.transform.scale(
					pygame.image.load(ruta_icono).convert_alpha(), (24, 24)
				)	

	def dibujar_inventario(self, pantalla, game_state):
		ancho = 320
		alto = 310

		ancho_panel_reciclaje = 260
		separacion_paneles = 12

		ancho_total = ancho_panel_reciclaje + separacion_paneles + ancho

		inicio_x = (pantalla.get_width() - ancho_total) // 2

		ventana = pygame.Rect(
			inicio_x + ancho_panel_reciclaje + separacion_paneles,
			(pantalla.get_height() - alto) // 2,
			ancho,
			alto,
		)

		pantalla.blit(
			self.sprite_fondo_inventario,
			ventana.topleft,
		)

		
		if self.text_renderer is not None:
			self.text_renderer.dibujar_texto(
				self.fuente,
				"RECURSOS",
				True,
				(255, 255, 255),
				(ventana.x + 20, ventana.y + 12),
			)

		recursos = [
			(
				self.sprite_creditos,
				"Créd. acumulados",
				game_state.creditos_acumulados,
			),
			(
				self.sprite_zanahoria,
				"Zanahorias",
				game_state.zanahorias_cosechadas,
			),
			(
				self.sprites_cosechas["papas_cosechadas"],
				"Papas",
				game_state.papas_cosechadas,
			),
			(
				self.sprites_cosechas["tomates_cosechadas"],
				"Tomates",
				game_state.tomates_cosechadas,
			),
			(
				self.sprites_cosechas["repollos_cosechadas"],
				"Repollos",
				game_state.repollos_cosechadas,
			),
			(
				self.sprite_materiales,
				"Materiales",
				game_state.materiales,
			),
			(
				self.sprite_chatarra,
				"Chatarra",
				game_state.chatarra,
			),
		]

		self.dibujar_estado_reciclaje(
			pantalla,
			game_state,
			ventana,
		)
		self.dibujar_estado_expediciones(
			pantalla,
			game_state,
			ventana,
		)
		y = ventana.y + 48

		for icono, nombre, cantidad in recursos:
			pantalla.blit(icono, (ventana.x + 20, y))

			if self.text_renderer is not None:
				self.text_renderer.dibujar_texto(
					self.fuente,
					f"{nombre}: {cantidad}",
					True,
					(255, 255, 255),
					(ventana.x + 55, y + 2),
				)

			y += 32
		self.dibujar_estado_reciclaje(
			pantalla,
			game_state,
			ventana,
		)
		if self.text_renderer is not None:
			self.text_renderer.dibujar_texto(
				self.fuente_ayuda,
				"Tab: cerrar",
				True,
				(200, 200, 200),
				(ventana.centerx, ventana.bottom - 8),
				ancla="midbottom",
			)


	
	def dibujar_estado_reciclaje(self, pantalla, game_state, ventana_recursos):
		ancho = 190
		alto = 175
		separacion = 10

		alto_total_notas = 175 + 10 + 145

		ventana = pygame.Rect(
			ventana_recursos.left - ancho - separacion,
			ventana_recursos.centery - alto_total_notas // 2,
			ancho,
			alto,
		)

		color_papel = (249, 232, 151)
		color_sombra = (0, 0, 0, 65)
		color_texto = (75, 62, 35)
		color_linea = (224, 205, 125)
		color_cinta = (230, 215, 165)

		sombra = pygame.Surface(ventana.size, pygame.SRCALPHA)
		pygame.draw.rect(
			sombra,
			color_sombra,
			sombra.get_rect().inflate(-4, -4),
			border_radius=3,
		)

		pantalla.blit(sombra, (ventana.x + 5, ventana.y + 6))

		pygame.draw.rect(pantalla, color_papel, ventana)
		pygame.draw.rect(pantalla, (225, 207, 137), ventana, 2)

		tamano_doblez = 17

		pygame.draw.polygon(
			pantalla,
			(226, 209, 147),
			[
				(ventana.right - tamano_doblez, ventana.top),
				(ventana.right, ventana.top + tamano_doblez),
				(ventana.right - tamano_doblez, ventana.top + tamano_doblez),
			],
		)

		pygame.draw.line(
			pantalla,
			(205, 186, 125),
			(ventana.right - tamano_doblez, ventana.top),
			(ventana.right - tamano_doblez, ventana.top + tamano_doblez),
			1,
		)

		cinta = pygame.Rect(
			ventana.centerx - 24,
			ventana.y - 4,
			48,
			12,
		)
		pygame.draw.rect(pantalla, color_cinta, cinta)

		for y in range(ventana.y + 48, ventana.bottom - 10, 25):
			pygame.draw.line(
				pantalla,
				color_linea,
				(ventana.x + 12, y),
				(ventana.right - 12, y),
				1,
			)

		if self.text_renderer is None:
			return

		self.text_renderer.dibujar_texto(
			self.fuente_ayuda,
			"RECICLAJE",
			True,
			color_texto,
			(ventana.x + 12, ventana.y + 12),
		)

		# El edificio todavía no fue construido.
		if not game_state.reciclajeComprado:
			lineas = [
				"Transforma la",
				"chatarra en",
				"materiales útiles.",
				"",
				"Construye el edificio",
				"de reciclaje para",
				"comenzar.",
			]

			fuente_descripcion = LocalizedFont(None, 16)

			y = ventana.y + 52

			for linea in lineas:
				if linea:
					self.text_renderer.dibujar_texto(
						fuente_descripcion,
						linea,
						True,
						color_texto,
						(ventana.x + 12, y),
					)
				y += 17

		elif game_state.estado_procesamiento == "procesandose":

			dias_transcurridos = (
				game_state.dia_actual
				- game_state.dia_inicio_procesamiento
			)

			dias_restantes = max(0, 2 - dias_transcurridos)

			self.text_renderer.dibujar_texto(
				self.fuente_ayuda,
				"Procesando...",
				True,
				(76, 112, 65),
				(ventana.x + 12, ventana.y + 52),
			)

			self.text_renderer.dibujar_texto(
				self.fuente_ayuda,
				f"Chatarra: {game_state.chatarra_en_proceso}",
				True,
				color_texto,
				(ventana.x + 12, ventana.y + 88),
			)

			if dias_restantes > 0:
				texto_dias = f"Faltan {dias_restantes} dias"
				color_dias = (145, 91, 35)
			else:
				texto_dias = "Listo para retirar"
				color_dias = (76, 112, 65)

			self.text_renderer.dibujar_texto(
				self.fuente_ayuda,
				texto_dias,
				True,
				color_dias,
				(ventana.x + 12, ventana.y + 125),
			)

		else:

			self.text_renderer.dibujar_texto(
				self.fuente_ayuda,
				"Sin actividad",
				True,
				color_texto,
				(ventana.x + 12, ventana.y + 65),
			)

			self.text_renderer.dibujar_texto(
				self.fuente_ayuda,
				"No hay reciclajes",
				True,
				color_texto,
				(ventana.x + 12, ventana.y + 95),
			)

			self.text_renderer.dibujar_texto(
				self.fuente_ayuda,
				"en curso.",
				True,
				color_texto,
				(ventana.x + 12, ventana.y + 120),
			)



	def dibujar_estado_expediciones(self, pantalla, game_state, ventana_recursos):
		ancho = 190
		alto = 145
		separacion = 10

		alto_total_notas = 175 + 10 + 145

		ventana = pygame.Rect(
			ventana_recursos.left - ancho - separacion,
			ventana_recursos.centery - alto_total_notas // 2 + 175 + 10,
			ancho,
			alto,
		)

		# Colores de papel azul.
		color_papel = (180, 215, 225)
		color_borde = (125, 175, 190)
		color_texto = (40, 65, 75)
		color_linea = (145, 190, 200)
		color_cinta = (205, 225, 225)

		# Sombra.
		sombra = pygame.Surface(ventana.size, pygame.SRCALPHA)
		pygame.draw.rect(
			sombra,
			(0, 0, 0, 65),
			sombra.get_rect().inflate(-4, -4),
		)
		pantalla.blit(sombra, (ventana.x + 5, ventana.y + 6))

		# Papel.
		pygame.draw.rect(pantalla, color_papel, ventana)
		pygame.draw.rect(pantalla, color_borde, ventana, 2)

		# Doble esquina.
		tamano_doblez = 17
		pygame.draw.polygon(
			pantalla,
			(155, 195, 205),
			[
				(ventana.right - tamano_doblez, ventana.top),
				(ventana.right, ventana.top + tamano_doblez),
				(ventana.right - tamano_doblez, ventana.top + tamano_doblez),
			],
		)

		pygame.draw.line(
			pantalla,
			color_borde,
			(ventana.right - tamano_doblez, ventana.top),
			(ventana.right - tamano_doblez, ventana.top + tamano_doblez),
			1,
		)

		# Cinta adhesiva.
		cinta = pygame.Rect(ventana.centerx - 24, ventana.y - 4, 48, 12)
		pygame.draw.rect(pantalla, color_cinta, cinta)

		# Líneas decorativas.
		for y in range(ventana.y + 45, ventana.bottom - 8, 27):
			pygame.draw.line(
				pantalla,
				color_linea,
				(ventana.x + 12, y),
				(ventana.right - 12, y),
				1,
			)

		if self.text_renderer is None:
			return

		fuente = self.fuente_ayuda

		# Título.
		self.text_renderer.dibujar_texto(
			fuente,
			"EXPEDICIONES",
			True,
			color_texto,
			(ventana.x + 12, ventana.y + 12),
		)

		
		# El edificio todavía no fue construido.
		if not game_state.expedicionesComprado:
			lineas = [
				"Envía el Rover a",
				"explorar Marte y",
				"descubrir recursos.",
				"",
				"Construye el centro",
				"de expediciones.",
			]

			fuente_descripcion = LocalizedFont(None, 16)

			y = ventana.y + 47

			for linea in lineas:
				if linea:
					self.text_renderer.dibujar_texto(
						fuente_descripcion,
						linea,
						True,
						color_texto,
						(ventana.x + 12, y),
					)
				y += 16

		else:
			destino = game_state.expedicion_activa

			if destino is not None:
				nombres_destinos = {
					"jezero": "Cráter Jezero",
					"marineris": "Valles Marineris",
					"olimpo": "Monte Olimpo",
				}

				nombre_destino = nombres_destinos.get(destino, destino)

				dias_restantes = max(
					0,
					game_state.dia_finalizacion_expedicion
					- game_state.dia_actual,
				)

				self.text_renderer.dibujar_texto(
					fuente,
					"Rover en misión",
					True,
					(130, 95, 35),
					(ventana.x + 12, ventana.y + 48),
				)

				self.text_renderer.dibujar_texto(
					fuente,
					nombre_destino,
					True,
					color_texto,
					(ventana.x + 12, ventana.y + 75),
				)

				texto_dias = (
					"Regreso pendiente"
					if dias_restantes == 0
					else f"Faltan {dias_restantes} días"
				)

				self.text_renderer.dibujar_texto(
					fuente,
					texto_dias,
					True,
					(130, 95, 35),
					(ventana.x + 12, ventana.y + 102),
				)

			else:
				self.text_renderer.dibujar_texto(
					fuente,
					"Rover disponible",
					True,
					(55, 125, 85),
					(ventana.x + 12, ventana.y + 60),
				)




	def dibujar(
		self,
		pantalla,
		game_state,
		mostrar_chatarra=False,
		mostrar_procesamiento=False,
		mostrar_materiales=False,
		y_inicial=46,
		dentro_zona_segura=True,
	):
		lineas = []
		# Panel del HUD: día, oxígeno y créditos
		escala = 3
		posicion_x = pantalla.get_width() - self.sprite_hud_oxigeno.get_width() - 10
		posicion_y = 10

		rect_hud = self.sprite_hud_oxigeno.get_rect(
			topleft=(posicion_x, posicion_y)
		)

		# Dibujar primero el panel de fondo
		pantalla.blit(self.sprite_hud_oxigeno, rect_hud)

		# Día actual
		if self.text_renderer is not None:
			self.text_renderer.dibujar_texto(
				self.fuente,
				str(game_state.dia_actual),
				True,
				(255, 255, 255),
				(posicion_x + 40, posicion_y + 20),
			)
		centros_estrella = (
			(posicion_x + 79, posicion_y + 20),
			(posicion_x + 97, posicion_y + 20),
			(posicion_x + 115, posicion_y + 20),
			(posicion_x + 88, posicion_y + 36),
			(posicion_x + 106, posicion_y + 36),
		)
		for indice, centro in enumerate(centros_estrella):
			sprite_estrella = self.sprite_estrella
			estrella_completada = (
				indice == 0 and game_state.estrella_centro_datos
			) or (
				indice == 1 and game_state.estrella_expediciones
			) or (
				indice == 2 and game_state.estrella_generador
			) or (
				indice == 3 and game_state.reciclajeDisponible
			) or (
				indice == 4 and game_state.estrella_creditos
			)
			if estrella_completada:
				sprite_estrella = self.sprite_estrella_encendida
			pantalla.blit(
				sprite_estrella,
				sprite_estrella.get_rect(center=centro),
			)

		# Barra de oxígeno
		ancho_barra = 37 * escala
		alto_barra = 5 * escala

		rect_barra = pygame.Rect(
			posicion_x + 4 * escala,
			posicion_y + 15 * escala,
			ancho_barra,
			alto_barra,
		)

		# Fondo de la barra
		pygame.draw.rect(
			pantalla,
			(35, 43, 48),
			rect_barra,
		)

		# Porcentaje de oxígeno restante según el máximo actual
		oxigeno_maximo = max(1, game_state.oxigeno_maximo)

		porcentaje_oxigeno = max(
			0,
			min(1, game_state.oxigeno / oxigeno_maximo),
		)

		ancho_relleno = round(
			ancho_barra * porcentaje_oxigeno,
		)

		color_oxigeno = (
			(75, 200, 245)
			if dentro_zona_segura
			else (245, 105, 70)
		)

		if ancho_relleno > 0:
			pygame.draw.rect(
				pantalla,
				color_oxigeno,
				(
					rect_barra.x,
					rect_barra.y,
					ancho_relleno,
					alto_barra,
				),
			)

		# Indicador de zona segura, debajo de los créditos
		if dentro_zona_segura:
			sprite_estado = self.sprite_safe
			escala_estado = 1.0
		else:
			sprite_estado = self.sprite_danger

			tiempo = pygame.time.get_ticks() / 250
			escala_estado = 1.0 + 0.08 * (
				(1 + math.sin(tiempo)) / 2
			)

		ancho = max(1, int(sprite_estado.get_width() * escala_estado))
		alto = max(1, int(sprite_estado.get_height() * escala_estado))

		sprite_animado = pygame.transform.scale(
			sprite_estado,
			(ancho, alto),
		)

		# Centrar el indicador debajo de los créditos
		centro_x = posicion_x + self.sprite_hud_oxigeno.get_width() // 2
		posicion_indicador_y = posicion_y + 95 + 5

		rect_estado = sprite_animado.get_rect(
			midtop=(centro_x, posicion_indicador_y)
		)

		pantalla.blit(sprite_animado, rect_estado)

		# Créditos
		pantalla.blit(
			self.sprite_creditos,
			(posicion_x + 6, posicion_y + 65),
		)

		if self.text_renderer is not None:
			self.text_renderer.dibujar_texto(
				self.fuente,
				str(game_state.creditos),
				True,
				(255, 255, 255),
				(posicion_x + 30, posicion_y + 70),
			)

		""" y = y_inicial
		pantalla.blit(self.sprite_zanahoria, (10, y))
		cantidad_zanahorias = self.fuente.render(
			str(game_state.zanahorias_cosechadas), True, (255, 255, 255)
		)
		pantalla.blit(cantidad_zanahorias, (42, y + 6))
		y += 34

		for atributo, sprite in self.sprites_cosechas.items():
			pantalla.blit(sprite, (10, y))
			cantidad = self.fuente.render(
				str(getattr(game_state, atributo)), True, (255, 255, 255)
			)
			pantalla.blit(cantidad, (42, y + 6))
			y += 34

		

		if mostrar_chatarra:
			pantalla.blit(self.sprite_chatarra, (10, y))
			cantidad_chatarra = self.fuente.render(
				str(game_state.chatarra), True, (255, 255, 255)
			)
			pantalla.blit(cantidad_chatarra, (42, y + 5))
			y += 34
		
		if mostrar_materiales:
			pantalla.blit(self.sprite_materiales, (10, y))
			cantidad_materiales = self.fuente.render(
				str(game_state.materiales), True, (255, 255, 255)
			)
			pantalla.blit(cantidad_materiales, (42, y + 5))
 """	

		if self.mostrar_inventario:
			self.dibujar_inventario(pantalla, game_state)
