"""Desafio 1 - Interpretador da bola (versão 3: máquina de estados + cálculo separado).

O programa tem duas partes que rodam em sequência, uma vez por quadro:
  1) MÁQUINA DE ESTADOS: decide quanto confiar no detector (VISTA / PERDIDA / AUSENTE)
  2) CÁLCULO: transforma a caixa em lado e distância (função `interpretar_caixa`)
"""
import math
from enum import Enum

LARGURA, ALTURA = 640, 480
ABERTURA_GRAUS = 70
DIAMETRO_BOLA = 0.14      # m
ALTURA_CAMERA = 0.45      # m
LIMITE_CENTRO = 10        # graus para cada lado
LIMITE_PERTO = 0.5        # m
QUADROS_MEMORIA = 3       # falhas seguidas toleradas (as falhas do kit duram até 2 quadros)
TOLERANCIA_RAZAO = 0.15   # a bola é redonda: altura/largura deve ficar em 1 +/- 15%

# distância focal em pixels (vem da abertura de 70° em 640 px)
F = (LARGURA / 2) / math.tan(math.radians(ABERTURA_GRAUS / 2))


class Estado(Enum):
    VISTA = 'vista'        # o detector achou a bola neste quadro
    PERDIDA = 'perdida'    # o detector falhou há pouco: mantém a última resposta
    AUSENTE = 'ausente'    # falhou por tempo demais: a bola saiu de vista


# ---------------------------------------------------------------- PARTE 2: cálculo
def interpretar_caixa(x_min, y_min, x_max, y_max):
    """Caixa em pixels -> (lado, distância no chão em m, perto). Não guarda nada entre quadros."""
    # lado: centro da caixa -> ângulo
    x_centro = (x_min + x_max) / 2
    angulo = math.degrees(math.atan((x_centro - LARGURA / 2) / F))
    if angulo < -LIMITE_CENTRO:
        lado = 'esquerda'
    elif angulo > LIMITE_CENTRO:
        lado = 'direita'
    else:
        lado = 'centro'

    # tamanho da bola em pixels: média se a caixa parece redonda, senão só a altura
    largura_px = x_max - x_min
    altura_px = y_max - y_min
    razao = altura_px / largura_px
    if abs(razao - 1) <= TOLERANCIA_RAZAO:
        tamanho_px = (largura_px + altura_px) / 2
    else:
        tamanho_px = altura_px

    # linha reta Z -> distância no chão (Pitágoras com a altura da câmera)
    z = F * DIAMETRO_BOLA / tamanho_px
    distancia = math.sqrt(max(z ** 2 - ALTURA_CAMERA ** 2, 0.0))
    return lado, distancia, distancia <= LIMITE_PERTO


# ---------------------------------------------------------------- PARTE 1: estados
class InterpretadorBola:
    def __init__(self):
        # Estado padrão = AUSENTE: o campo de visão começa sem detectar nada,
        # então o robô só passa a VISTA quando o detector achar a bola.
        self.estado = Estado.AUSENTE
        self.quadros_perdida = 0
        # última resposta boa (reaproveitada enquanto PERDIDA)
        self.lado = 'centro'
        self.distancia = None
        self.perto = False

    def processar(self, t, deteccao, x_min, y_min, x_max, y_max):
        self._atualizar_estado(bool(deteccao))

        if self.estado == Estado.VISTA:
            self.lado, self.distancia, self.perto = interpretar_caixa(x_min, y_min, x_max, y_max)
        elif self.estado == Estado.AUSENTE:
            self.distancia, self.perto = None, False
        # PERDIDA: não recalcula, mantém lado/distância/perto da última resposta boa

        return {'bola_vista': self.estado != Estado.AUSENTE, 'lado': self.lado,
                'perto': self.perto, 'distancia_m': self.distancia}

    def _atualizar_estado(self, detectou):
        """Transições: VISTA -> PERDIDA -> AUSENTE, e de qualquer um -> VISTA se detectou."""
        if detectou:
            self.estado = Estado.VISTA
            self.quadros_perdida = 0
        elif self.estado == Estado.VISTA:
            self.estado = Estado.PERDIDA
            self.quadros_perdida = 1
        elif self.estado == Estado.PERDIDA:
            self.quadros_perdida += 1
        # AUSENTE sem detecção: continua AUSENTE

        if self.estado == Estado.PERDIDA and self.quadros_perdida > QUADROS_MEMORIA:
            self.estado = Estado.AUSENTE
