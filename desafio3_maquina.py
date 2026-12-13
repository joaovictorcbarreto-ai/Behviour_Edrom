"""Desafio 3 - Máquina de estados finita do tipo MOORE.

Em uma máquina de Moore a AÇÃO depende só do ESTADO em que a máquina está (e não da entrada).
Formalmente: (Q, entradas, delta, q0, lambda)
    Q        = conjunto de estados (abaixo)
    delta    = função de transição: (estado atual, entradas) -> próximo estado   [_proximo_estado]
    q0       = estado inicial                                                    [PARADO]
    lambda   = função de saída: estado -> ação                                   [SAIDA]

A cada passo (10 vezes por segundo):  1) calcula o próximo estado   2) devolve a ação desse estado.
"""

# ------------------------------------------------------------------ estados (Q)
PARADO = 'parado'                          # bola perto: não precisa andar
PROCURAR = 'procurar'                      # não vê a bola: gira procurando
ANDAR = 'andar'                            # vê a bola e ela está longe: anda até ela
LEVANTAR_FRENTE = 'levantar_frente'        # caiu de frente: levanta
LEVANTAR_COSTAS = 'levantar_costas'        # caiu de costas: levanta
ESPERA_POS_LEVANTAR = 'espera_pos_levantar'  # acabou de levantar: fica parado 1,5 s

# ------------------------------------------------------------------ saída (lambda): estado -> ação
# É a única tabela que define o que o robô FAZ. Note que ESPERA_POS_LEVANTAR e PARADO têm a mesma ação
# ('parar'), mas são estados diferentes porque o que acontece DEPOIS é diferente (essa é a "conta" de Moore).
SAIDA = {
    PARADO: 'parar',
    PROCURAR: 'procurar',
    ANDAR: 'andar',
    LEVANTAR_FRENTE: 'levantar_frente',
    LEVANTAR_COSTAS: 'levantar_costas',
    ESPERA_POS_LEVANTAR: 'parar',
}

TEMPO_ESPERA_POS_LEVANTAR = 1.5   # s (enunciado)
TOLERANCIA_TEMPO = 1e-6           # para comparar tempos em ponto flutuante (t = 0.1, 0.2, ...)


class MaquinaEstados:
    def __init__(self):
        self.estado = PARADO         # q0
        self.t_entrada = None        # instante em que entrou no estado atual (para o temporizador)

    # -------------------------------------------------------------- função de transição (delta)
    def _proximo_estado(self, t, bola_vista, lado, perto, queda):
        # Regra de prioridade máxima, valendo em QUALQUER estado: se caiu, tem que levantar.
        if queda == 'caido_frente':
            return LEVANTAR_FRENTE
        if queda == 'caido_costas':
            return LEVANTAR_COSTAS

        # A partir daqui o robô está em pé (queda == 'em_pe').
        if self.estado in (LEVANTAR_FRENTE, LEVANTAR_COSTAS):
            return ESPERA_POS_LEVANTAR           # terminou de levantar: espera 1,5 s

        if self.estado == ESPERA_POS_LEVANTAR:
            if t - self.t_entrada < TEMPO_ESPERA_POS_LEVANTAR - TOLERANCIA_TEMPO:
                return ESPERA_POS_LEVANTAR       # ainda dentro dos 1,5 s: continua parado
            # acabou a espera: decide pelo que vê (mesma regra dos estados normais)

        # Estados "normais" (PARADO, PROCURAR, ANDAR, e saída da espera): decide pela bola.
        if not bola_vista:
            return PROCURAR
        if perto:
            return PARADO
        return ANDAR

    # -------------------------------------------------------------- um passo da máquina
    def passo(self, t, bola_vista, lado, perto, queda):
        """Chamado 10 vezes por segundo.

        Entrada: t (s), bola_vista (bool), lado ('esquerda'/'centro'/'direita'),
                 perto (bool), queda ('em_pe'/'caido_frente'/'caido_costas').
        Saída: 'andar', 'procurar', 'parar', 'levantar_frente' ou 'levantar_costas'.
        """
        proximo = self._proximo_estado(t, bola_vista, lado, perto, queda)
        if proximo != self.estado or self.t_entrada is None:
            self.t_entrada = t                   # entrou num estado novo: reinicia o temporizador
        self.estado = proximo
        return SAIDA[self.estado]                # Moore: a ação só depende do estado
