import math

# ============================================================ parâmetros (cada um tem um motivo, ver README)
SIGMA_BASE = 0.10         # m: erro da posição da bola mesmo muito perto (medido nos dados do kit)
SIGMA_POR_METRO = 0.08    # m por metro: o erro cresce com a distância (cerca de 0,10 m a 0,5 m e 0,45 m a 4,5 m)
DIST_DESCARTE = 7.0       # m: leitura bem além do alcance nominal (5 m) é descartada
ANG_DESCARTE = math.radians(75)   # alcance nominal de 60° para cada lado
PORTAO_SIGMAS = 3.0       # duas leituras "concordam" se a distância entre elas for menor que 3 desvios combinados
VEL_MAX_BOLA = 5.0        # m/s: quanto a bola pode andar entre passos sem a leitura ser suspeita (portão temporal)
MEMORIA_SAIDA = 0.5       # s: sem ninguém ver a bola, ainda declara a última posição por até este tempo (depois: None)
MEMORIA_PAPEL = 3.0       # s: para decidir o atacante, a última posição vale por mais tempo
ALFA = 0.6                # suavização: peso da leitura nova (1 = sem suavizar)
LIM_GIRO = 0.8            # rad por passo: giro maior que isso não é físico (no kit o máximo normal é 0,36)
MARGEM_TROCA = 0.2        # m: outro robô precisa estar mais perto da bola por mais que isso para virar atacante
PASSOS_TROCA = 2          # ...durante este número de passos seguidos (histerese)
PREV_TAU = 0.5            # s: constante de tempo da previsão de movimento da bola fora de vista (0 = só segura a última posição)
PREV_MAX = 1.5            # m: a previsão nunca desloca a posição mais que isso
BETA_VEL = 0.5            # suavização da velocidade estimada da bola
POSE_VELHA = 1.0          # s: robô sem mandar pose há mais que isso não pode ser atacante


def _ok(v):
    """Valor presente e válido (nem None, nem NaN)."""
    return v is not None and v == v


def _dif_ang(a, b):
    """Diferença a - b enrolada em [-pi, pi]."""
    return (a - b + math.pi) % (2 * math.pi) - math.pi


class _EstimadorBola:
    """Fusão cooperativa: junta o que cada robô mede da bola em UMA posição no campo."""

    def __init__(self, n):
        self.n = n
        self.theta_ult = [None] * n      # último theta válido (rad), para detectar troca de unidade
        self.graus = [False] * n         # True: este robô está mandando theta em graus
        self.pose = [None] * n           # última pose válida (x, y, theta em rad)
        self.pose_t = [None] * n         # instante em que cada pose chegou
        self.bola = None                 # (x, y) estimado (usado internamente e para os papéis)
        self.t_bola = None               # instante da última atualização
        self.pendente = None             # candidato isolado e suspeito, esperando confirmação
        self.vel = (0.0, 0.0)            # velocidade estimada da bola (m/s)

    # ---------------------------------------------------------------- 1) pose confiável
    def _theta_rad(self, i, th):
        """Padroniza o theta logo na entrada: tudo em radianos e em [-pi, pi].
        Corrige theta que chega em graus no lugar de radianos (visto no kit: robô r2, episódio 4)."""
        ult = self.theta_ult[i]
        if ult is None:
            self.graus[i] = abs(th) > 25          # só um chute inicial: theta acumulado normal chega a ~18 rad
        else:
            dif_rad = abs(_dif_ang(th, ult))
            dif_graus = abs(_dif_ang(math.radians(th), ult))
            if self.graus[i]:
                if dif_graus > LIM_GIRO and dif_rad <= LIM_GIRO:
                    self.graus[i] = False
            elif dif_rad > LIM_GIRO and dif_graus <= LIM_GIRO:
                self.graus[i] = True
        th_rad = math.radians(th) if self.graus[i] else th
        th_rad = _dif_ang(th_rad, 0.0)                # padroniza: radianos em [-pi, pi]
        self.theta_ult[i] = th_rad
        return th_rad

    # ---------------------------------------------------------------- 2) medida de cada robô -> mapa
    def _candidatos(self, t, robos):
        cand = []
        for i, r in enumerate(robos):
            if r is None or not (_ok(r.get('x')) and _ok(r.get('y')) and _ok(r.get('theta'))):
                continue
            th = self._theta_rad(i, r['theta'])
            self.pose[i] = (r['x'], r['y'], th)
            self.pose_t[i] = t
            d, a = r.get('bola_dist'), r.get('bola_ang')
            if not (_ok(d) and _ok(a)) or d > DIST_DESCARTE or abs(a) > ANG_DESCARTE:
                continue
            cand.append((r['x'] + d * math.cos(th + a), r['y'] + d * math.sin(th + a),
                         SIGMA_BASE + SIGMA_POR_METRO * d))
        return cand

    # ---------------------------------------------------------------- 3) escolher em quem confiar
    def _escolher(self, cand):
        """Agrupa leituras que concordam entre si e fica com o maior grupo (consenso)."""
        melhor = None
        for a in cand:
            grupo = [b for b in cand if math.hypot(a[0] - b[0], a[1] - b[1]) <= PORTAO_SIGMAS * math.hypot(a[2], b[2])]
            peso = sum(1.0 / b[2] ** 2 for b in grupo)
            zx = sum(b[0] / b[2] ** 2 for b in grupo) / peso     # média ponderada: quem está mais perto pesa mais
            zy = sum(b[1] / b[2] ** 2 for b in grupo) / peso
            prox_ant = -math.hypot(zx - self.bola[0], zy - self.bola[1]) if self.bola else 0.0
            chave = (len(grupo), prox_ant, peso)    # 1º: mais leituras concordando; 2º: mais perto do passado; 3º: peso
            if melhor is None or chave > melhor[0]:
                melhor = (chave, zx, zy, math.sqrt(1.0 / peso), len(grupo))
        return melhor[1], melhor[2], melhor[3], melhor[4]

    # ---------------------------------------------------------------- 4) um passo
    def atualizar(self, t, robos):
        cand = self._candidatos(t, robos)
        if not cand:                                     # ninguém vê: segura a última por um tempo
            if self.bola is not None and t - self.t_bola > MEMORIA_PAPEL:
                self.bola = None
            return self.bola
        zx, zy, sig, n_acordo = self._escolher(cand)
        if self.bola is None:
            self.bola, self.t_bola = (zx, zy), t
            return self.bola
        dt = min(max(t - self.t_bola, 0.0), 1.0)
        portao = PORTAO_SIGMAS * sig + VEL_MAX_BOLA * dt
        longe = math.hypot(zx - self.bola[0], zy - self.bola[1]) > portao
        if longe and n_acordo < 2:                       # leitura isolada e longe do passado: pode ser outlier
            if self.pendente and math.hypot(zx - self.pendente[0], zy - self.pendente[1]) <= PORTAO_SIGMAS * sig + 0.3:
                self.bola, self.t_bola, self.pendente = (zx, zy), t, None   # se repetiu, a bola andou de verdade
            else:
                self.pendente = (zx, zy)                 # guarda e espera o próximo passo
            return self.bola                             # (não aceita ainda; mantém a posição anterior)
        self.pendente = None
        a = 1.0 if longe else ALFA                       # bola se moveu de verdade (consenso): não suaviza
        ant = self.bola
        self.bola = (self.bola[0] + a * (zx - self.bola[0]), self.bola[1] + a * (zy - self.bola[1]))
        if dt >= 0.05:
            vx, vy = (self.bola[0] - ant[0]) / dt, (self.bola[1] - ant[1]) / dt
            self.vel = (BETA_VEL * self.vel[0] + (1 - BETA_VEL) * vx, BETA_VEL * self.vel[1] + (1 - BETA_VEL) * vy)
        self.t_bola = t
        return self.bola


    def posicao_relativa(self, i, bola):
        """Posição do robô i em relação à bola (a bola é a origem). Mesma distância que no mapa, só que
        escrita com a bola como referência: é a distância que decide quem vai na bola."""
        p = self.pose[i]
        return (p[0] - bola[0], p[1] - bola[1]) if p else None

    def posicao_declarada(self, t):
        """Posição que o time declara: None quando a última leitura é velha (a bola pode ter andado)."""
        if self.bola is None or self.t_bola is None or t - self.t_bola > MEMORIA_SAIDA:
            return None
        idade = t - self.t_bola
        if PREV_TAU > 0 and idade > 0:                   # bola some de vista: continua andando, mas freando
            k = PREV_TAU * (1.0 - math.exp(-idade / PREV_TAU))
            dx, dy = self.vel[0] * k, self.vel[1] * k
            n = math.hypot(dx, dy)
            if n > PREV_MAX:
                dx, dy = dx * PREV_MAX / n, dy * PREV_MAX / n
            return (self.bola[0] + dx, self.bola[1] + dy)
        return self.bola


class _Atacante:
    """Escolhe UM atacante: o robô mais perto da bola estimada, com histerese para não ficar trocando."""

    def __init__(self):
        self.atual = None
        self.cont = 0

    def decidir(self, t, bola, estimador, robos):
        n = estimador.n
        vivos = [estimador.pose[i] is not None and t - estimador.pose_t[i] <= POSE_VELHA for i in range(n)]
        if bola is None or not any(vivos):               # sem bola: mantém quem já era (ou o 1º robô vivo)
            if self.atual is None or (any(vivos) and not vivos[self.atual]):
                self.atual = vivos.index(True) if any(vivos) else 0
            return self.atual
        dist = []
        for i in range(n):
            rel = estimador.posicao_relativa(i, bola)    # onde o robô i está, com a bola como origem
            dist.append(math.hypot(rel[0], rel[1]) if vivos[i] and rel else float('inf'))
        melhor = dist.index(min(dist))
        if self.atual is None or not vivos[self.atual]:  # ainda não havia atacante, ou ele sumiu: troca já
            self.atual, self.cont = melhor, 0
        elif melhor != self.atual and dist[melhor] < dist[self.atual] - MARGEM_TROCA:
            self.cont += 1
            if self.cont >= PASSOS_TROCA:
                self.atual, self.cont = melhor, 0
        else:
            self.cont = 0
        return self.atual


class DecisorPapeis:
    def __init__(self):
        self.est = _EstimadorBola(2)
        self.atq = _Atacante()

    def passo(self, t, r1, r2):
        robos = [r1, r2]
        bola = self.est.atualizar(t, robos)
        i = self.atq.decidir(t, bola, self.est, robos)
        papeis = ['atacante' if k == i else 'defensor' for k in range(2)]
        decl = self.est.posicao_declarada(t)
        return papeis[0], papeis[1], (decl[0] if decl else None), (decl[1] if decl else None)
