# Pink Cyber — Desktop standalone build

Versão desktop com interface gráfica escura/neon pink, baseada na referência enviada.

## O que o usuário final precisa
Somente o arquivo `PinkCyber.exe` gerado pelo processo de build. Ele não precisa instalar Python.

## Gerar o executável
- Em Windows: dê dois cliques em `BUILD_EXE.bat` (Python 3.11 x64 é necessário apenas para compilar).
- Sem Python local: siga `BUILD_EXE_GITHUB.md` para compilar no GitHub Actions.

O resultado é `dist/PinkCyber.exe`, um executável de arquivo único, sem console.

## Recursos
- Dashboard com status do motor e resumo da última análise.
- Seleção de arquivo ou pasta para análise.
- SHA-256, regras YARA locais e heurísticas básicas.
- Inventário de processos (somente leitura).
- Monitoramento de pasta escolhido pelo usuário.
- Relatório JSON salvo como `PinkCyber_Report.json` na pasta do usuário.

## Limitações
Este é um protótipo experimental, não um antivírus comercial. Não fornece proteção em kernel, inspeção de memória, bloqueio de execução, quarentena, remoção automática, análise de tráfego ou atualização de assinaturas. O monitor observa somente a pasta escolhida e não bloqueia arquivos. Ausência de alertas não garante segurança.

O motor não apaga, move, coloca em quarentena nem encerra processos.
