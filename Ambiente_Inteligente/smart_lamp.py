import smart_obj_pb2 as SmartObject
from equipamento import Equipamento


class Lampada(Equipamento):

    def __init__(self):
        super().__init__('Lampada', SmartObject.ACTUATOR, 10)
        self.ligada = False

    def ler_status(self):
        return 'ligada' if self.ligada else 'desligada'

    def executar(self, comando):
        if comando.acao == SmartObject.LIGAR:
            self.ligada = True
        elif comando.acao == SmartObject.DESLIGAR:
            self.ligada = False
        else:
            return 'a lâmpada só aceita ligar e desligar'
        return ''


if __name__ == '__main__':
    Lampada().iniciar()
