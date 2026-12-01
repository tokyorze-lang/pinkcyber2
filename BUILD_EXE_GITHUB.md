# Gerar PinkCyber.exe sem instalar Python no seu computador

O ZIP inclui um workflow do GitHub Actions. Ele compila o executável em um runner Windows hospedado pelo GitHub.

1. Crie um repositório no GitHub.
2. Envie todos os arquivos desta pasta para o repositório.
3. Abra a aba **Actions** e execute **Build Pink Cyber Windows EXE**.
4. Ao terminar, baixe o artefato `PinkCyber-Windows-EXE`.
5. Extraia o ZIP baixado. Ele contém `PinkCyber.exe`.

O computador que vai executar o EXE não precisa de Python. A compilação é que precisa de um ambiente Windows com as dependências; o workflow fornece esse ambiente automaticamente.
