import smart_obj_pb2 as SmartObject
from equipamento import Equipamento

TEMP_MIN = 16
TEMP_MAX = 30


class ArCondicionado(Equipamento):

    def __init__(self):
        super().__init__('Ar-condicionado', SmartObject.ACTUATOR, 10)
        self.ligado = False
        self.temperatura = 24

    def ler_status(self):
        if self.ligado:
            return 'ligado em {} °C'.format(self.temperatura)
        return 'desligado'

    def executar(self, comando):
        if comando.acao == SmartObject.LIGAR:
            self.ligado = True
        elif comando.acao == SmartObject.DESLIGAR:
            self.ligado = False
        elif not self.ligado:
            return 'ligue o ar-condicionado antes de mudar a temperatura'
        elif not TEMP_MIN <= comando.valor <= TEMP_MAX:
            return 'a temperatura vai de {} a {} °C'.format(TEMP_MIN, TEMP_MAX)
        else:
            self.temperatura = comando.valor
        return ''


if __name__ == '__main__':
    ArCondicionado().iniciar()
