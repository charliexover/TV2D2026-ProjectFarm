
import math
import random

import pygame


class CloudShadows:
    def __init__(self, world_size):
        self.world_size = world_size
        self.ultimo_tiempo = pygame.time.get_ticks()

        self.capas = [
            {
                "textura": self._crear_textura(
                    tamano=1020,
                    resolucion=50,
                    frecuencia=2,
                    detalle=5,
                    semilla=20,
                    opacidad=60,
                ),
                "velocidad": (-10.0, 1.5),
                "offset": [0.0, 0.0],
            },
            {
                "textura": self._crear_textura(
                    tamano=512,
                    resolucion=64,
                    frecuencia=3,
                    detalle=7,
                    semilla=85,
                    opacidad=12,
                ),
                "velocidad": (-6.0, 2.0),
                "offset": [0.0, 0.0],
            },
        ]

    @staticmethod
    def _fade(t):
        return t * t * t * (t * (t * 6 - 15) + 10)

    @staticmethod
    def _lerp(a, b, t):
        return a + (b - a) * t

    @classmethod
    def _perlin(cls, x, y, gradientes, frecuencia):
        gx = x * frecuencia
        gy = y * frecuencia

        x0 = math.floor(gx)
        y0 = math.floor(gy)

        fx = gx - x0
        fy = gy - y0

        x1 = (x0 + 1) % frecuencia
        y1 = (y0 + 1) % frecuencia

        x0 %= frecuencia
        y0 %= frecuencia

        g00 = gradientes[y0][x0]
        g10 = gradientes[y0][x1]
        g01 = gradientes[y1][x0]
        g11 = gradientes[y1][x1]

        n00 = g00[0] * fx + g00[1] * fy
        n10 = g10[0] * (fx - 1) + g10[1] * fy
        n01 = g01[0] * fx + g01[1] * (fy - 1)
        n11 = g11[0] * (fx - 1) + g11[1] * (fy - 1)

        u = cls._fade(fx)
        v = cls._fade(fy)

        nx0 = cls._lerp(n00, n10, u)
        nx1 = cls._lerp(n01, n11, u)

        return cls._lerp(nx0, nx1, v)

    @staticmethod
    def _crear_gradientes(frecuencia, rng):
        gradientes = []

        for _ in range(frecuencia):
            fila = []

            for _ in range(frecuencia):
                angulo = rng.uniform(0, math.tau)

                fila.append((
                    math.cos(angulo),
                    math.sin(angulo),
                ))

            gradientes.append(fila)

        return gradientes

    def _crear_textura(
        self,
        tamano,
        resolucion,
        frecuencia,
        detalle,
        semilla,
        opacidad,
    ):
        rng = random.Random(semilla)

        gradientes_grandes = self._crear_gradientes(
            frecuencia, rng
        )

        gradientes_detalle = self._crear_gradientes(
            detalle, rng
        )

        textura = pygame.Surface(
            (resolucion, resolucion),
            pygame.SRCALPHA,
        )

        for y in range(resolucion):
            for x in range(resolucion):
                nx = x / resolucion
                ny = y / resolucion

                ruido_grande = self._perlin(
                    nx,
                    ny,
                    gradientes_grandes,
                    frecuencia,
                )

                ruido_detalle = self._perlin(
                    nx,
                    ny,
                    gradientes_detalle,
                    detalle,
                )

                # Las formas grandes dominan la silueta.
                ruido = (
                    ruido_grande * 0.90
                    + ruido_detalle * 0.10
                )

                valor = 0.5 + ruido * 0.9

                # Umbral para formar masas de nubes.
                umbral = 0.50

                # Transición corta para conservar bordes pixelados.
                transicion = 0.12

                intensidad = max(
                    0.0,
                    min(
                        1.0,
                        (valor - umbral) / transicion,
                    ),
                )

                intensidad = (
                    intensidad * intensidad
                    * (3 - 2 * intensidad)
                )

                alpha = round(intensidad * opacidad)

                textura.set_at(
                    (x, y),
                    (19, 21, 28, alpha),
                )

        # Escalado sin suavizado para conservar los píxeles.
        return pygame.transform.scale(
            textura,
            (tamano, tamano),
        )

    def update(self):
        ahora = pygame.time.get_ticks()

        dt = min(
            max(0.0, (ahora - self.ultimo_tiempo) / 1000),
            0.05,
        )

        self.ultimo_tiempo = ahora

        for capa in self.capas:
            velocidad_x, velocidad_y = capa["velocidad"]
            textura = capa["textura"]

            capa["offset"][0] = (
                capa["offset"][0] + velocidad_x * dt
            ) % textura.get_width()

            capa["offset"][1] = (
                capa["offset"][1] + velocidad_y * dt
            ) % textura.get_height()

    def draw(self, pantalla, camera, origen_mapa):
        mapa_rect = camera.apply(
            pygame.Rect(origen_mapa, self.world_size)
        )

        area_visible = mapa_rect.clip(pantalla.get_rect())

        if area_visible.width <= 0 or area_visible.height <= 0:
            return

        clip_anterior = pantalla.get_clip()
        pantalla.set_clip(area_visible)

        for capa in self.capas:
            textura = capa["textura"]

            ancho = textura.get_width()
            alto = textura.get_height()

            offset_x = int(capa["offset"][0])
            offset_y = int(capa["offset"][1])

            inicio_x = (
                mapa_rect.left + offset_x
                + math.floor(
                    (area_visible.left - mapa_rect.left - offset_x) / ancho
                ) * ancho
            )

            inicio_y = (
                mapa_rect.top + offset_y
                + math.floor(
                    (area_visible.top - mapa_rect.top - offset_y) / alto
                ) * alto
            )

            y = inicio_y

            while y < area_visible.bottom:
                x = inicio_x

                while x < area_visible.right:
                    pantalla.blit(textura, (x, y))
                    x += ancho

                y += alto

        pantalla.set_clip(clip_anterior)
