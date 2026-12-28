import threading
import time

ALVO_MIN = 16
ALVO_MAX = 30


# Equipamento simulado, usado por todos os exemplos desta pasta: a temperatura
# anda aos poucos até o alvo. O que muda entre os exemplos é só a forma de
# chamar o ler() e o mudar_alvo() a partir de outro programa.
class Termostato:

    def __init__(self):
        self.temperatura = 28.0
        self.alvo = 24
        self.ultima = time.monotonic()
        self.lock = threading.Lock()  # os servidores atendem com várias threads

    # Cada segundo que passa tira 10% da distância até o alvo
    def atualizar(self):
        agora = time.monotonic()
        distancia = (self.temperatura - self.alvo) * 0.9 ** (agora - self.ultima)
        self.temperatura = self.alvo + distancia
        self.ultima = agora

    def ler(self):
        with self.lock:
            self.atualizar()
            return {'temperatura': round(self.temperatura, 2), 'alvo': self.alvo}

    def mudar_alvo(self, alvo):
        if type(alvo) is not int or not ALVO_MIN <= alvo <= ALVO_MAX:
            raise ValueError(f'o alvo deve ser um inteiro de {ALVO_MIN} a {ALVO_MAX}')
        with self.lock:
            self.atualizar()
            self.alvo = alvo
        return self.ler()
