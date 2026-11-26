import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch
from io import StringIO

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from biblioteca.banco_dados import BancoDados
from biblioteca.biblioteca import Biblioteca
from livros.livro import Livro
from pessoas.aluno import Aluno
from pessoas.professor import Professor
from relatorios.relatorio import Relatorio
from menu import executar_menu


class TesteBibliotecaEmMemoria(unittest.TestCase):
    def setUp(self):
        self.biblioteca = Biblioteca()

    def test_cadastrar_livro_e_pessoa(self):
        self.assertTrue(self.biblioteca.adicionar_livro(Livro(1, "Livro A", "Autor A")))
        self.assertTrue(self.biblioteca.adicionar_pessoa(Aluno("Ana", "100", "Engenharia")))
        self.assertIsNotNone(self.biblioteca.buscar_livro(1))
        self.assertIsNotNone(self.biblioteca.buscar_pessoa("100"))

    def test_nao_permitir_matricula_repetida(self):
        self.assertTrue(self.biblioteca.adicionar_pessoa(Aluno("Ana", "100", "Engenharia")))
        self.assertFalse(self.biblioteca.adicionar_pessoa(Professor("João", "100", "Matemática")))

    def test_nao_permitir_codigo_de_livro_repetido(self):
        self.assertTrue(self.biblioteca.adicionar_livro(Livro(1, "Livro A", "Autor A")))
        self.assertFalse(self.biblioteca.adicionar_livro(Livro(1, "Livro B", "Autor B")))

    def test_emprestimo_e_devolucao(self):
        self.biblioteca.adicionar_livro(Livro(1, "Livro A", "Autor A"))
        self.biblioteca.adicionar_pessoa(Aluno("Ana", "100", "Engenharia"))
        self.assertTrue(self.biblioteca.fazer_emprestimo(1, "100"))
        self.assertFalse(self.biblioteca.buscar_livro(1).disponivel)
        self.assertFalse(self.biblioteca.fazer_emprestimo(1, "100"))
        self.assertTrue(self.biblioteca.devolver_livro(1))
        self.assertTrue(self.biblioteca.buscar_livro(1).disponivel)

    def test_nao_emprestar_livro_ou_pessoa_inexistente(self):
        self.assertFalse(self.biblioteca.fazer_emprestimo(99, "nao-existe"))

    def test_relatorio_mostra_emprestimo(self):
        livro = Livro(1, "Livro A", "Autor A")
        pessoa = Aluno("Ana", "100", "Engenharia")
        self.biblioteca.adicionar_livro(livro)
        self.biblioteca.adicionar_pessoa(pessoa)
        self.biblioteca.fazer_emprestimo(1, "100")
        relatorio = Relatorio().listar_emprestimos(self.biblioteca.emprestimos)
        self.assertIn("Livro A", relatorio)
        self.assertIn("Ativo", relatorio)

    def test_menu_tem_acesso_as_operacoes_principais(self):
        entradas = [
            "1", "Livro A", "Autor A",
            "2", "Ana", "100", "Engenharia",
            "6", "1", "100",
            "8", "7", "1", "9", "1", "10", "100", "0"
        ]
        saida = StringIO()
        with patch("builtins.input", side_effect=entradas), patch("sys.stdout", saida):
            executar_menu(self.biblioteca)
        texto = saida.getvalue()
        self.assertIn("Livro cadastrado", texto)
        self.assertIn("Aluno cadastrado", texto)
        self.assertIn("Empréstimo realizado", texto)
        self.assertIn("Livro devolvido", texto)
        self.assertIn("Aluno: Ana", texto)


class TesteBancoDados(unittest.TestCase):
    def setUp(self):
        arquivo = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        arquivo.close()
        self.caminho = Path(arquivo.name)
        self.banco = BancoDados(self.caminho)
        self.biblioteca = Biblioteca(self.banco)

    def tearDown(self):
        try:
            self.banco.fechar()
        except Exception:
            pass
        self.caminho.unlink(missing_ok=True)

    def test_dados_continuam_salvos_apos_reabrir(self):
        self.biblioteca.adicionar_livro(Livro(1, "Livro A", "Autor A"))
        self.biblioteca.adicionar_pessoa(Aluno("Ana", "100", "Engenharia"))
        self.assertTrue(self.biblioteca.fazer_emprestimo(1, "100"))

        self.banco.fechar()
        self.banco = BancoDados(self.caminho)
        biblioteca_nova = Biblioteca(self.banco)

        self.assertEqual(len(biblioteca_nova.livros), 1)
        self.assertEqual(len(biblioteca_nova.pessoas), 1)
        self.assertEqual(len(biblioteca_nova.emprestimos), 1)
        self.assertFalse(biblioteca_nova.livros[0].disponivel)
        self.assertTrue(biblioteca_nova.devolver_livro(1))
        self.assertTrue(biblioteca_nova.buscar_livro(1).disponivel)

    def test_cadastrar_professor_no_banco(self):
        professor = Professor("Carlos", "200", "Computação")
        self.assertTrue(self.biblioteca.adicionar_pessoa(professor))
        self.banco.fechar()
        self.banco = BancoDados(self.caminho)
        biblioteca_nova = Biblioteca(self.banco)
        pessoa = biblioteca_nova.buscar_pessoa("200")
        self.assertEqual(
            pessoa.apresentar(),
            "Professor: Carlos | Matrícula: 200 | Departamento: Computação"
        )

    def test_menu_com_banco_salva_os_dados(self):
        entradas = [
            "1", "Livro Persistente", "Autor",
            "2", "Bia", "300", "Engenharia",
            "6", "1", "300", "0"
        ]
        with patch("builtins.input", side_effect=entradas), patch("sys.stdout", StringIO()):
            executar_menu(self.biblioteca)
        self.banco.fechar()
        self.banco = BancoDados(self.caminho)
        biblioteca_nova = Biblioteca(self.banco)
        self.assertEqual(biblioteca_nova.buscar_livro(1).titulo, "Livro Persistente")
        self.assertIsNotNone(biblioteca_nova.buscar_pessoa("300"))
        self.assertEqual(len(biblioteca_nova.emprestimos), 1)

    def test_nao_permitir_emprestimo_duplicado_enquanto_ativo(self):
        self.biblioteca.adicionar_livro(Livro(1, "Livro A", "Autor A"))
        self.biblioteca.adicionar_pessoa(Aluno("Ana", "100", "Engenharia"))
        self.assertTrue(self.biblioteca.fazer_emprestimo(1, "100"))
        self.assertFalse(self.biblioteca.fazer_emprestimo(1, "100"))
        self.assertEqual(len(self.banco.carregar_emprestimos()), 1)


    def test_crud_livro_com_banco(self):
        self.biblioteca.adicionar_livro(Livro(1, "Livro A", "Autor A"))
        self.assertTrue(self.biblioteca.editar_livro(1, "Livro B", "Autor B"))
        self.assertEqual(self.biblioteca.buscar_livro(1).titulo, "Livro B")
        self.assertTrue(self.biblioteca.excluir_livro(1))
        self.assertIsNone(self.biblioteca.buscar_livro(1))

    def test_crud_pessoa_com_banco(self):
        self.biblioteca.adicionar_pessoa(Aluno("Ana", "100", "Engenharia"))
        self.assertTrue(self.biblioteca.editar_pessoa("100", "Ana Maria", "Computação"))
        pessoa = self.biblioteca.buscar_pessoa("100")
        self.assertEqual(pessoa.nome, "Ana Maria")
        self.assertEqual(pessoa.curso, "Computação")
        self.assertTrue(self.biblioteca.excluir_pessoa("100"))
        self.assertIsNone(self.biblioteca.buscar_pessoa("100"))

    def test_nao_excluir_registros_com_historico(self):
        self.biblioteca.adicionar_livro(Livro(1, "Livro A", "Autor A"))
        self.biblioteca.adicionar_pessoa(Aluno("Ana", "100", "Engenharia"))
        self.assertTrue(self.biblioteca.fazer_emprestimo(1, "100"))
        self.assertFalse(self.biblioteca.excluir_livro(1))
        self.assertFalse(self.biblioteca.excluir_pessoa("100"))


if __name__ == "__main__":
    unittest.main()
