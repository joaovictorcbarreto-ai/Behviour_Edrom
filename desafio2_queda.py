"""Desafio 2 - Interpretador de queda (versão 1).

SAÍDA (o que o conferir.py lê): 'em_pe', 'caido_frente' ou 'caido_costas'.
SITUAÇÃO (atributo `situacao`, só para entender o robô): parado, andando, caindo, caido, levantando.

Ideia: estimar o ângulo do tronco (+ = para a frente) fundindo acelerômetro e giroscópio
(filtro complementar) e usar a velocidade de rotação (gy) para antecipar a queda.
O gabarito (rotulo_real) NÃO é usado aqui: só o conferir.py o usa para conferir.
"""
import math
from collections import deque

# ---- parâmetros (cada um pode ser justificado e variado nos gráficos)
LIMITE_ENTRADA = 60.0     # graus: tronco inclinado além disso = caído (definição do enunciado)
LIMITE_SAIDA = 25.0       # graus: histerese. Volta a em_pe só abaixo disso
LEITURAS_ENTRADA = 2      # leituras seguidas acima do limite de entrada
LEITURAS_SAIDA = 5        # leituras seguidas abaixo do limite de saída
ALFA = 0.98               # filtro complementar: peso do giroscópio (o resto vem do acelerômetro)
ANGULO_ANTECIPA = 35.0    # graus: a antecipação só vale com o tronco já inclinado assim...
GY_ANTECIPA = 1.5         # rad/s: ...e girando para o mesmo lado, rápido
LEITURAS_ANTECIPA = 2
GY_ANDANDO = 0.2          # rad/s: desvio padrão de gy em 1 s que separa andando de parado
TAXA_LEVANTANDO = 10.0    # graus/s: |ângulo| aumentando mais rápido que isso = caindo
# 'levantando' = os 3 sinais se OPONDO ao que tinham na queda, na janela de ~0,5 s:
OPOE_ANGULO = 10.0        # graus: o ângulo (no sentido da queda) diminuiu pelo menos isso
OPOE_AX = 1.0             # m/s²: ax se afastou do valor de queda (frente: ax subiu; costas: ax desceu)
OPOE_GY = 0.15            # rad/s: gy (no sentido da queda) ficou negativo, isto é, girando ao contrário
SATURACAO = 19.6          # m/s²


class InterpretadorQueda:
    def __init__(self):
        self.estado = 'em_pe'          # saída: 3 rótulos
        self.situacao = 'parado'       # situação: 5 valores
        self.angulo = None             # graus, + = tronco para a frente
        self.t_anterior = None
        self.hist_gy = deque(maxlen=50)      # ~1 s a 50 Hz
        self.hist_ang = deque(maxlen=25)     # ~0,5 s
        self.hist_ax = deque(maxlen=25)
        self.levantando = False              # trava: uma vez que começa, só termina quando o ângulo para de diminuir
        self.cont_entrada = 0
        self.cont_antecipa = 0
        self.cont_saida = 0
        self.sinal = 0                 # +1 frente, -1 costas (fixado ao cair)

    def processar(self, t, ax, ay, az, gx, gy, gz):
        dt = 0.02 if self.t_anterior is None else t - self.t_anterior
        if not (0 < dt < 0.1):
            dt = 0.02
        self.t_anterior = t

        # 1) ângulo do tronco: acelerômetro (gravidade) corrige o giroscópio integrado
        ax = max(-SATURACAO, min(SATURACAO, ax))
        az = max(-SATURACAO, min(SATURACAO, az))
        ang_acel = math.degrees(math.atan2(-ax, az))
        gy_graus = math.degrees(gy)
        if self.angulo is None:
            self.angulo = ang_acel
        else:
            self.angulo = ALFA * (self.angulo + gy_graus * dt) + (1 - ALFA) * ang_acel
        self.hist_gy.append(gy)
        self.hist_ang.append(self.angulo)
        self.hist_ax.append(ax)

        # 2) estados (3 rótulos de saída)
        if self.estado == 'em_pe':
            if abs(self.angulo) > LIMITE_ENTRADA:
                self.cont_entrada += 1
            else:
                self.cont_entrada = 0
            mesmo_lado = gy * self.angulo > 0
            if abs(self.angulo) > ANGULO_ANTECIPA and mesmo_lado and abs(gy) > GY_ANTECIPA:
                self.cont_antecipa += 1
            else:
                self.cont_antecipa = 0
            if self.cont_entrada >= LEITURAS_ENTRADA or self.cont_antecipa >= LEITURAS_ANTECIPA:
                self.sinal = 1 if self.angulo > 0 else -1
                self.estado = 'caido_frente' if self.sinal > 0 else 'caido_costas'
                self.cont_saida = 0
        else:
            if abs(self.angulo) < LIMITE_SAIDA:
                self.cont_saida += 1
            else:
                self.cont_saida = 0
            if self.cont_saida >= LEITURAS_SAIDA:
                self.estado = 'em_pe'
                self.cont_entrada = 0
                self.cont_antecipa = 0

        # 3) situação (só informativa)
        self.situacao = self._situacao(gy)
        return self.estado

    def _opondo(self):
        """Os três sinais, vistos no sentido da queda, se opondo ao que eram (reação de levantar)?
        Retorna (ângulo diminuindo, ax se afastando, gy oposto)."""
        if len(self.hist_ang) < 20 or self.sinal == 0:
            return False, False, False
        s = self.sinal
        d_ang = s * (self.hist_ang[-1] - self.hist_ang[0])          # < 0: tronco voltando
        d_ax = -s * (self.hist_ax[-1] - self.hist_ax[0])            # < 0: ax saindo do valor de queda
        gy_med = s * sum(list(self.hist_gy)[-10:]) / 10             # < 0: girando no sentido contrário
        return d_ang < -OPOE_ANGULO, d_ax < -OPOE_AX, gy_med < -OPOE_GY

    def _situacao(self, gy):
        taxa = 0.0   # variação de |ângulo| em graus/s na última ~0,5 s
        if len(self.hist_ang) >= 10:
            taxa = (abs(self.hist_ang[-1]) - abs(self.hist_ang[0])) / (0.02 * (len(self.hist_ang) - 1))
        if self.estado != 'em_pe':
            if taxa > TAXA_LEVANTANDO:
                self.levantando = False
                return 'caindo'
            ang_volta, ax_afasta, gy_oposto = self._opondo()
            if ang_volta and ax_afasta and gy_oposto:
                self.levantando = True                 # os 3 sinais se opõem: começou a levantar
            elif not ang_volta:
                self.levantando = False                # o ângulo parou de diminuir: não está mais levantando
            return 'levantando' if self.levantando else 'caido'
        self.levantando = False
        if abs(gy) > GY_ANTECIPA and gy * self.angulo > 0 and taxa > TAXA_LEVANTANDO:
            return 'caindo'
        n = len(self.hist_gy)
        media = sum(self.hist_gy) / n
        desvio = (sum((v - media) ** 2 for v in self.hist_gy) / n) ** 0.5
        return 'andando' if desvio > GY_ANDANDO else 'parado'
