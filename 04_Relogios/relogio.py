import time


# Relógio simulado: a hora do computador com um erro em segundos. Assim dá para
# ter várias máquinas com horas diferentes no mesmo computador.
class Relogio:

    def __init__(self, erro):
        self.erro = erro

    def agora(self):
        return time.time() + self.erro

    def ajustar(self, segundos):
        self.erro += segundos


# Mostra a hora com milissegundos
def formatar(hora):
    return time.strftime('%H:%M:%S', time.localtime(hora)) + f'.{int(hora % 1 * 1000):03d}'
