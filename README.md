# Auto-Expert — Gestão de Oficina

Projeto individual desenvolvido em Python para apoiar a gestão de uma oficina automóvel.

## Funcionalidades

- Registo de veículos com matrícula, marca, modelo, versão, quilómetros e cliente.
- Consulta e pesquisa de veículos por matrícula ou cliente.
- Edição dos dados dos veículos registados.
- Catálogo de peças e serviços.
- Adição, edição e eliminação de artigos do catálogo.
- Associação de várias peças a cada veículo.
- Preenchimento automático da descrição e do preço através do catálogo.
- Aplicação e alteração de descontos por artigo.
- Cálculo da mão de obra por hora e respetivas horas de trabalho.
- Cálculo automático do IVA à taxa de 23%.
- Consulta e emissão de estimativas de reparação.
- Exportação de estimativas para ficheiros TXT.
- Alteração do estado das reparações.
- Conclusão e arquivo das reparações no histórico.
- Consulta do histórico de reparações concluídas.
- Relatórios com faturação prevista, média dos orçamentos e reparação mais cara.
- Agenda de revisões, com possibilidade de criar, consultar, marcar como realizada e eliminar marcações.
- Armazenamento de dados em JSON.
- Criação automática de cópias de segurança do ficheiro JSON.
- Recuperação dos dados através da cópia de segurança, quando necessário.

## Tecnologias utilizadas

- Python 3.10 ou superior.
- JSON para armazenamento dos dados.
- Módulo `Decimal` para melhorar a precisão dos cálculos monetários.
- Biblioteca `unittest` para testes automáticos.

O projeto utiliza módulos incluídos na instalação normal do Python, não sendo necessária a instalação de pacotes externos.

## Como executar

1. Descarregar ou clonar o repositório.
2. Abrir a pasta do projeto no Visual Studio Code ou no Terminal.
3. Executar o programa:

```bash
python3 main.py
```

Na primeira execução, caso não exista um ficheiro de dados, o programa cria os dados iniciais automaticamente.

## Executar os testes

Para executar os testes automáticos, utilizar:

```bash
python3 -m unittest -v
```

## Estrutura do projeto

| Ficheiro | Descrição |
|---|---|
| `main.py` | Menus e interação com o utilizador. |
| `funcoes_oficina.py` | Funções de processamento, cálculos e gestão dos dados. |
| `dados_oficina.json` | Ficheiro principal de armazenamento dos dados. |
| `dados_oficina.json.bak` | Cópia de segurança dos dados anteriores, quando existente. |
| `testes.py` | Testes automáticos do projeto. |
| `AI-LOG.md` | Registo da utilização da Inteligência Artificial. |
| `.gitignore` | Ficheiros e pastas excluídos do Git. |

## Armazenamento e segurança dos dados

Os dados são guardados localmente no ficheiro `dados_oficina.json`.

Antes de atualizar o ficheiro principal, o programa cria uma cópia de segurança com o nome `dados_oficina.json.bak`.

Se o ficheiro principal estiver danificado, o programa tenta recuperar os dados através da cópia de segurança. Se não existir uma cópia válida, apresenta um erro em vez de criar dados novos e arriscar perder informação.

## Utilização de Inteligência Artificial

Foi utilizado o ChatGPT como assistente de programação para analisar o código, identificar erros, sugerir melhorias, apoiar a criação e revisão de testes e melhorar a documentação.

As sugestões foram analisadas e verificadas antes de serem integradas no projeto. A autora é responsável pela validação do funcionamento e pela compreensão das funcionalidades implementadas.

## Limitações

- Aplicação executada através de uma consola.
- Os dados são armazenados localmente em JSON.
- Não existe uma base de dados multiutilizador.
- A taxa de IVA está definida no código a 23%.
- Não existe integração com sistemas externos de faturação.
- O ficheiro SQLite eventualmente presente no repositório não é utilizado pelo programa nesta versão.

## Nota sobre faturação

O programa permite gerar estimativas de reparação em formato TXT.

Estes documentos são demonstrativos e não correspondem a faturas fiscais certificadas. Não substituem um programa de faturação certificado.
