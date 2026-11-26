# Minha Biblioteca — Desk App III

Terminal com banco de dados SQLite e operações CRUD para livros, alunos e professores.

## Como executar

Abra o terminal nesta pasta e execute:

```bash
python main.py
```

O arquivo `biblioteca.db` será criado automaticamente. Os dados continuam salvos quando o programa é fechado.

## Funcionalidades

- Cadastrar, consultar, editar e excluir livros.
- Cadastrar, consultar, editar e excluir alunos e professores.
- Registrar empréstimos e devoluções.
- Consultar o histórico de empréstimos.
- Impedir a exclusão de livros e pessoas que tenham histórico de empréstimos.

## Testes

```bash
python -m unittest discover -s tests -v
```

## Link do Video Youtube
## https://youtu.be/ttKMzVAfzgA
