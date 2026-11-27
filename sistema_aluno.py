import sqlite3

NOME_BANCO = "escola.db"


def conectar():
    """Cria e retorna a conexão com o banco de dados SQLite."""
    return sqlite3.connect(NOME_BANCO)


def criar_tabela():
    """Cria a tabela de alunos automaticamente caso ela ainda não exista."""
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            idade INTEGER NOT NULL,
            nota REAL NOT NULL
        )
    """)
    conexao.commit()
    conexao.close()


# --- FUNÇÕES DE VALIDAÇÃO ---


def ler_nome(mensagem="Digite o nome do aluno: "):
    while True:
        nome = input(mensagem).strip()
        if len(nome) >= 2 and not nome.isdigit():
            return nome
        print("❌ Erro: Digite um nome válido (mínimo 2 letras e não pode ser apenas números).")


def ler_idade(mensagem="Digite a idade do aluno: "):
    while True:
        try:
            idade = int(input(mensagem))
            if 0 < idade <= 120:
                return idade
            print("❌ Erro: A idade deve estar entre 1 e 120 anos.")
        except ValueError:
            print("❌ Erro: Digite um número inteiro válido para a idade.")


def ler_nota(mensagem="Digite a nota do aluno (0 a 10): "):
    while True:
        try:
            nota = float(input(mensagem).replace(",", "."))
            if 0.0 <= nota <= 10.0:
                return nota
            print("❌ Erro: A nota deve ser entre 0 e 10.")
        except ValueError:
            print("❌ Erro: Digite um valor numérico válido para a nota.")


def ler_id(mensagem="Digite o ID do aluno: "):
    while True:
        try:
            id_aluno = int(input(mensagem))
            if id_aluno > 0:
                return id_aluno
            print("❌ Erro: O ID deve ser um número positivo.")
        except ValueError:
            print("❌ Erro: Digite um número inteiro válido para o ID.")


def aluno_existe(id_aluno):
    """Verifica no banco se um aluno com o ID informado existe."""
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT id FROM alunos WHERE id = ?", (id_aluno,))
    resultado = cursor.fetchone()
    conexao.close()
    return resultado is not None


# --- FUNCIONALIDADES DO MENU ---


def cadastrar_aluno():
    print("\n--- ➕ CADASTRAR ALUNO ---")
    nome = ler_nome()
    idade = ler_idade()
    nota = ler_nota()

    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "INSERT INTO alunos (nome, idade, nota) VALUES (?, ?, ?)",
        (nome, idade, nota)
    )
    conexao.commit()
    conexao.close()
    print(f"✅ Aluno '{nome}' cadastrado com sucesso!")


def listar_alunos():
    print("\n--- 📋 LISTA DE ALUNOS ---")
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT id, nome, idade, nota FROM alunos")
    alunos = cursor.fetchall()
    conexao.close()

    if not alunos:
        print("ℹ️ Nenhum aluno cadastrado no sistema.")
        return

    print(f"{'ID':<5} | {'NOME':<25} | {'IDADE':<6} | {'NOTA':<5}")
    print("-" * 50)
    for aluno in alunos:
        print(f"{aluno[0]:<5} | {aluno[1]:<25} | {aluno[2]:<6} | {aluno[3]:<5.2f}")


def buscar_aluno_por_nome():
    print("\n--- 🔍 BUSCAR ALUNO PELO NOME ---")
    nome_busca = input("Digite o nome (ou parte do nome) do aluno: ").strip()

    if not nome_busca:
        print("❌ Erro: O campo de busca não pode ficar vazio.")
        return

    conexao = conectar()
    cursor = conexao.cursor()
    # O operador LIKE com % permite encontrar nomes parciais (ex: "Maria" acha "Maria Silva")
    cursor.execute(
        "SELECT id, nome, idade, nota FROM alunos WHERE nome LIKE ?",
        (f"%{nome_busca}%",)
    )
    encontrados = cursor.fetchall()
    conexao.close()

    if not encontrados:
        print(f"ℹ️ Nenhum aluno encontrado com o nome '{nome_busca}'.")
        return

    print(f"\n{'ID':<5} | {'NOME':<25} | {'IDADE':<6} | {'NOTA':<5}")
    print("-" * 50)
    for aluno in encontrados:
        print(f"{aluno[0]:<5} | {aluno[1]:<25} | {aluno[2]:<6} | {aluno[3]:<5.2f}")


def atualizar_aluno():
    print("\n--- ✏️ ATUALIZAR DADOS DE UM ALUNO ---")
    id_aluno = ler_id("Digite o ID do aluno que deseja atualizar: ")

    if not aluno_existe(id_aluno):
        print(f"❌ Erro: Nenhum aluno encontrado com o ID {id_aluno}.")
        return

    print("Informe os novos dados:")
    novo_nome = ler_nome("Novo nome: ")
    nova_idade = ler_idade("Nova idade: ")
    nova_nota = ler_nota("Nova nota (0 a 10): ")

    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute(
        "UPDATE alunos SET nome = ?, idade = ?, nota = ? WHERE id = ?",
        (novo_nome, nova_idade, nova_nota, id_aluno)
    )
    conexao.commit()
    conexao.close()
    print(f"✅ Dados do aluno ID {id_aluno} atualizados com sucesso!")


def remover_aluno():
    print("\n--- 🗑️ REMOVER ALUNO ---")
    id_aluno = ler_id("Digite o ID do aluno que deseja remover: ")

    if not aluno_existe(id_aluno):
        print(f"❌ Erro: Nenhum aluno encontrado com o ID {id_aluno}.")
        return

    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("DELETE FROM alunos WHERE id = ?", (id_aluno,))
    conexao.commit()
    conexao.close()
    print(f"✅ Aluno ID {id_aluno} removido com sucesso!")


def mostrar_media_geral():
    print("\n--- 📊 MÉDIA GERAL DAS NOTAS ---")
    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT AVG(nota) FROM alunos")
    resultado = cursor.fetchone()[0]
    conexao.close()

    if resultado is None:
        print("ℹ️ Não há alunos cadastrados para calcular a média.")
    else:
        print(f"📈 A média geral das notas da turma é: {resultado:.2f}")


# --- MENU PRINCIPAL ---


def menu():
    criar_tabela()  # Garante que o banco e a tabela existam ao iniciar

    while True:
        print("\n" + "=" * 35)
        print("   SISTEMA DE CADASTRO DE ALUNOS")
        print("=" * 35)
        print("1. Cadastrar aluno")
        print("2. Listar todos os alunos")
        print("3. Buscar aluno pelo nome")
        print("4. Atualizar dados de um aluno")
        print("5. Remover aluno")
        print("6. Mostrar média geral das notas")
        print("7. Sair")
        print("=" * 35)

        opcao = input("Escolha uma opção (1-7): ").strip()

        if opcao == "1":
            cadastrar_aluno()
        elif opcao == "2":
            listar_alunos()
        elif opcao == "3":
            buscar_aluno_por_nome()
        elif opcao == "4":
            atualizar_aluno()
        elif opcao == "5":
            remover_aluno()
        elif opcao == "6":
            mostrar_media_geral()
        elif opcao == "7":
            print("👋 Encerrando o sistema. Até mais!")
            break
        else:
            print("❌ Opção inválida! Digite um número de 1 a 7.")


if __name__ == "__main__":
    menu()

