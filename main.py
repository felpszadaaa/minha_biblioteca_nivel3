from biblioteca.banco_dados import BancoDados
from biblioteca.biblioteca import Biblioteca
from menu import executar_menu


def main():
    banco = BancoDados()
    biblioteca = Biblioteca(banco)

    try:
        executar_menu(biblioteca)
    finally:
        banco.fechar()


if __name__ == "__main__":
    main()
