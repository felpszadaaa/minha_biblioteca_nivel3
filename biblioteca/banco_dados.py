import sqlite3
from pathlib import Path


class BancoDados:
    def __init__(self, caminho=None):
        if caminho is None:
            caminho = Path(__file__).resolve().parent.parent / "biblioteca.db"
        self.caminho = str(caminho)
        self.conexao = sqlite3.connect(self.caminho)
        self.conexao.execute("PRAGMA foreign_keys = ON")
        self.criar_tabelas()

    def criar_tabelas(self):
        with self.conexao:
            self.conexao.execute("""
                CREATE TABLE IF NOT EXISTS livros (
                    codigo INTEGER PRIMARY KEY,
                    titulo TEXT NOT NULL,
                    autor TEXT NOT NULL,
                    disponivel INTEGER NOT NULL DEFAULT 1
                )
            """)
            self.conexao.execute("""
                CREATE TABLE IF NOT EXISTS pessoas (
                    matricula TEXT PRIMARY KEY,
                    nome TEXT NOT NULL,
                    tipo TEXT NOT NULL,
                    curso TEXT,
                    departamento TEXT
                )
            """)
            self.conexao.execute("""
                CREATE TABLE IF NOT EXISTS emprestimos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    matricula TEXT NOT NULL,
                    codigo INTEGER NOT NULL,
                    ativo INTEGER NOT NULL DEFAULT 1,
                    data_emprestimo TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    data_devolucao TEXT,
                    FOREIGN KEY (matricula) REFERENCES pessoas(matricula),
                    FOREIGN KEY (codigo) REFERENCES livros(codigo)
                )
            """)

    def carregar_livros(self):
        return self.conexao.execute(
            "SELECT codigo, titulo, autor, disponivel FROM livros ORDER BY codigo"
        ).fetchall()

    def carregar_pessoas(self):
        return self.conexao.execute(
            "SELECT nome, matricula, tipo, curso, departamento FROM pessoas ORDER BY nome"
        ).fetchall()

    def carregar_emprestimos(self):
        return self.conexao.execute("""
            SELECT matricula, codigo, ativo
            FROM emprestimos
            ORDER BY id
        """).fetchall()

    def adicionar_livro(self, livro):
        with self.conexao:
            self.conexao.execute(
                "INSERT INTO livros (codigo, titulo, autor, disponivel) VALUES (?, ?, ?, ?)",
                (livro.codigo, livro.titulo, livro.autor, int(livro.disponivel))
            )

    def adicionar_pessoa(self, pessoa):
        tipo = "aluno" if hasattr(pessoa, "curso") else "professor"
        curso = getattr(pessoa, "curso", None)
        departamento = getattr(pessoa, "departamento", None)
        with self.conexao:
            self.conexao.execute("""
                INSERT INTO pessoas (matricula, nome, tipo, curso, departamento)
                VALUES (?, ?, ?, ?, ?)
            """, (pessoa.matricula, pessoa.nome, tipo, curso, departamento))

    def registrar_emprestimo(self, pessoa, livro):
        with self.conexao:
            cursor = self.conexao.execute(
                "SELECT disponivel FROM livros WHERE codigo = ?", (livro.codigo,)
            )
            resultado = cursor.fetchone()
            if resultado is None or resultado[0] == 0:
                raise ValueError("Livro não está disponível.")
            self.conexao.execute("""
                INSERT INTO emprestimos (matricula, codigo, ativo)
                VALUES (?, ?, 1)
            """, (pessoa.matricula, livro.codigo))
            self.conexao.execute(
                "UPDATE livros SET disponivel = 0 WHERE codigo = ?", (livro.codigo,)
            )

    def registrar_devolucao(self, codigo):
        with self.conexao:
            cursor = self.conexao.execute("""
                SELECT id FROM emprestimos
                WHERE codigo = ? AND ativo = 1
                ORDER BY id DESC LIMIT 1
            """, (codigo,))
            resultado = cursor.fetchone()
            if resultado is None:
                return False
            self.conexao.execute("""
                UPDATE emprestimos
                SET ativo = 0, data_devolucao = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (resultado[0],))
            self.conexao.execute(
                "UPDATE livros SET disponivel = 1 WHERE codigo = ?", (codigo,)
            )
            return True


    def editar_livro(self, livro):
        with self.conexao:
            cursor = self.conexao.execute(
                "UPDATE livros SET titulo = ?, autor = ? WHERE codigo = ?",
                (livro.titulo, livro.autor, livro.codigo)
            )
            return cursor.rowcount > 0

    def excluir_livro(self, codigo):
        with self.conexao:
            historico = self.conexao.execute(
                "SELECT 1 FROM emprestimos WHERE codigo = ? LIMIT 1", (codigo,)
            ).fetchone()
            if historico:
                return False
            cursor = self.conexao.execute("DELETE FROM livros WHERE codigo = ?", (codigo,))
            return cursor.rowcount > 0

    def editar_pessoa(self, pessoa):
        tipo = "aluno" if hasattr(pessoa, "curso") else "professor"
        curso = getattr(pessoa, "curso", None)
        departamento = getattr(pessoa, "departamento", None)
        with self.conexao:
            cursor = self.conexao.execute("""
                UPDATE pessoas SET nome = ?, tipo = ?, curso = ?, departamento = ?
                WHERE matricula = ?
            """, (pessoa.nome, tipo, curso, departamento, pessoa.matricula))
            return cursor.rowcount > 0

    def excluir_pessoa(self, matricula):
        with self.conexao:
            historico = self.conexao.execute(
                "SELECT 1 FROM emprestimos WHERE matricula = ? LIMIT 1", (matricula,)
            ).fetchone()
            if historico:
                return False
            cursor = self.conexao.execute(
                "DELETE FROM pessoas WHERE matricula = ?", (matricula,)
            )
            return cursor.rowcount > 0

    def fechar(self):
        self.conexao.close()
