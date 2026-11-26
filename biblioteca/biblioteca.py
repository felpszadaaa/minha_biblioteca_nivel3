from pessoas.aluno import Aluno
from pessoas.professor import Professor
from livros.livro import Livro
from emprestimos.emprestimo import Emprestimo


class Biblioteca:
    def __init__(self, banco=None):
        self.livros = []
        self.pessoas = []
        self.emprestimos = []
        self.banco = banco

        if self.banco is not None:
            self.carregar_dados()

    def carregar_dados(self):
        for codigo, titulo, autor, disponivel in self.banco.carregar_livros():
            livro = Livro(codigo, titulo, autor)
            livro.disponivel = bool(disponivel)
            self.livros.append(livro)

        for nome, matricula, tipo, curso, departamento in self.banco.carregar_pessoas():
            if tipo == "aluno":
                pessoa = Aluno(nome, matricula, curso or "")
            else:
                pessoa = Professor(nome, matricula, departamento or "")
            self.pessoas.append(pessoa)

        for matricula, codigo, ativo in self.banco.carregar_emprestimos():
            pessoa = self.buscar_pessoa(matricula)
            livro = self.buscar_livro(codigo)
            if pessoa is not None and livro is not None:
                emprestimo = Emprestimo(pessoa, livro)
                if not ativo:
                    emprestimo.devolver()
                self.emprestimos.append(emprestimo)

    def adicionar_livro(self, livro):
        if self.buscar_livro(livro.codigo) is not None:
            return False
        if self.banco is not None:
            self.banco.adicionar_livro(livro)
        self.livros.append(livro)
        return True

    def adicionar_pessoa(self, pessoa):
        if self.buscar_pessoa(pessoa.matricula) is not None:
            return False
        if self.banco is not None:
            self.banco.adicionar_pessoa(pessoa)
        self.pessoas.append(pessoa)
        return True

    def buscar_livro(self, codigo):
        for livro in self.livros:
            if livro.codigo == codigo:
                return livro
        return None

    def buscar_pessoa(self, matricula):
        for pessoa in self.pessoas:
            if pessoa.matricula == matricula:
                return pessoa
        return None

    def fazer_emprestimo(self, codigo, matricula):
        livro = self.buscar_livro(codigo)
        pessoa = self.buscar_pessoa(matricula)

        if livro is None or pessoa is None or not livro.disponivel:
            return False

        if self.banco is not None:
            self.banco.registrar_emprestimo(pessoa, livro)
        self.emprestimos.append(Emprestimo(pessoa, livro))
        return True

    def devolver_livro(self, codigo):
        for emprestimo in self.emprestimos:
            if emprestimo.livro.codigo == codigo and emprestimo.ativo:
                if self.banco is not None:
                    if not self.banco.registrar_devolucao(codigo):
                        return False
                emprestimo.devolver()
                return True
        return False


    def editar_livro(self, codigo, titulo, autor):
        livro = self.buscar_livro(codigo)
        if livro is None or not titulo or not autor:
            return False
        livro.titulo = titulo
        livro.autor = autor
        if self.banco is not None:
            self.banco.editar_livro(livro)
        return True

    def excluir_livro(self, codigo):
        livro = self.buscar_livro(codigo)
        if livro is None or not livro.disponivel:
            return False
        if self.banco is not None and not self.banco.excluir_livro(codigo):
            return False
        self.livros.remove(livro)
        return True

    def editar_pessoa(self, matricula, nome, detalhe):
        pessoa = self.buscar_pessoa(matricula)
        if pessoa is None or not nome or not detalhe:
            return False
        pessoa.nome = nome
        if isinstance(pessoa, Aluno):
            pessoa.curso = detalhe
        else:
            pessoa.departamento = detalhe
        if self.banco is not None:
            self.banco.editar_pessoa(pessoa)
        return True

    def excluir_pessoa(self, matricula):
        pessoa = self.buscar_pessoa(matricula)
        if pessoa is None:
            return False
        if any(e.pessoa.matricula == matricula for e in self.emprestimos):
            return False
        if self.banco is not None and not self.banco.excluir_pessoa(matricula):
            return False
        self.pessoas.remove(pessoa)
        return True

    def proximo_codigo(self):
        if not self.livros:
            return 1
        return max(livro.codigo for livro in self.livros) + 1
