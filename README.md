# Auto-Expert — Gestão de Oficina

Projeto individual desenvolvido em Python para apoiar a gestão simples de uma oficina automóvel.

## Funcionalidades
- Registo, consulta, pesquisa e edição de veículos, com registo de entrada e saída.
- Catálogo de peças e serviços, com possibilidade de editar e eliminar artigos.
- Gestão de stock, consulta de quantidades e reposição; o stock é descontado ao associar peças à reparação.
- Associação de peças a cada veículo.
- Cálculo de mão de obra, descontos, IVA (23%) e total do orçamento.
- Emissão e exportação de estimativas para ficheiro TXT.
- Emissão e consulta de documentos internos de faturação em TXT.
- Agenda de revisões com data, hora, matrícula e tipo de serviço.
- Base de dados SQLite (`auto_expert.db`) para persistência dos dados.
- Alteração do estado da reparação e arquivo no histórico.
- Relatório de veículos ativos, histórico e valores previstos.
- Armazenamento em JSON e cópia de segurança automática.

## Requisitos
- Python 3.10 ou superior.
- Não necessita de bibliotecas externas; utiliza apenas a biblioteca padrão do Python.

## Como executar
1. Descompactar a pasta do projeto.
2. Abrir a pasta `Cristiana_dionisio` no VS Code ou Terminal.
3. Executar:

   ```bash
   python3 main.py
   ```

4. A base de dados SQLite `auto_expert.db` é criada automaticamente na primeira execução. O ficheiro JSON é mantido como cópia de compatibilidade/segurança.
5. Para executar os testes automáticos:

   ```bash
   python3 -m unittest -v
   ```

## Ficheiros principais
- `main.py` — menus e interação com o utilizador.
- `funcoes_oficina.py` — funções de gestão e cálculos.
- `dados_oficina.json` — cópia dos dados em formato JSON.
- `auto_expert.db` — base de dados SQLite criada automaticamente.
- `testes.py` — testes automáticos das funções principais.

## Dados e cópias de segurança
O programa guarda os dados em `dados_oficina.json`. Antes de atualizar o ficheiro, cria uma cópia `dados_oficina.json.bak`. Se o JSON principal estiver danificado, tenta recuperar a cópia de segurança.

## Utilização de Inteligência Artificial
Foi utilizado o ChatGPT como assistente de programação para analisar o código, sugerir melhorias, apoiar a correção de erros e preparar testes e documentação. As decisões finais e a validação do funcionamento devem ser compreendidas e confirmadas pela autora.

## Limitações
- É uma aplicação de consola, não uma aplicação web.
- O IVA está definido a 23% no código.
- Os dados são guardados localmente num ficheiro JSON; não existe base de dados multiutilizador.


## Nota sobre faturação
A opção de faturação gera um documento interno de demonstração em TXT. Não é uma fatura fiscal certificada e não substitui um programa de faturação certificado nem cumpre, por si só, as obrigações fiscais aplicáveis em Portugal.


A agenda permite indicar a data, a matrícula e uma nota com os trabalhos a realizar, consultar as marcações por ordem cronológica, assinalar revisões como realizadas e eliminar marcações.
