from no import No, nome_do_no

# Relógio de Lamport: um contador no lugar da hora.
#   - todo evento soma 1
#   - ao receber uma mensagem, pula para o maior entre o seu valor e o que veio, e soma 1
# Garante que, se A causou B, o número de A é menor que o de B.
# O contrário não vale: um número menor não prova que um causou o outro.


class RelogioLamport:

    def __init__(self):
        self.valor = 0

    def evento(self):
        self.valor += 1
        return self.valor

    def receber(self, valor):
        self.valor = max(self.valor, valor) + 1
        return ''

    def __str__(self):
        return f'[{self.valor}]'


if __name__ == '__main__':
    No(nome_do_no(), RelogioLamport(), 6210).iniciar()
