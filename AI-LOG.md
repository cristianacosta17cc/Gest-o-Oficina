# AI-LOG — Registo de utilização de Inteligência Artificial

## Ferramenta utilizada
- ChatGPT (assistente de programação).

## Prompts relevantes e resultados

### 1. Análise inicial do projeto
**Pedido:** Analisar o ZIP do projeto Auto-Expert em Python, identificar problemas e propor melhorias antes da apresentação.

**Resultado:** Foi feita uma revisão da estrutura e das funcionalidades existentes. Foram identificados pontos a reforçar, incluindo validações, histórico, segurança dos dados e documentação.

### 2. Melhorias nos cálculos e nos dados
**Pedido:** Melhorar a precisão dos cálculos monetários e criar mecanismos de cópia de segurança e recuperação dos dados.

**Resultado:** O projeto passou a usar `Decimal` nos cálculos financeiros e a guardar uma cópia `.bak` antes de substituir o JSON principal. A recuperação da cópia é tentada quando o ficheiro principal está inválido.

### 3. Gestão de artigos e veículos
**Pedido:** Acrescentar opções para editar e eliminar artigos do catálogo e corrigir os dados de veículos já registados.

**Resultado:** Foram acrescentadas funções e opções no menu para editar/eliminar artigos e editar os dados principais de veículos ativos.

### 4. Iteração de correção
**Problema encontrado:** Na primeira integração das novas funcionalidades, a execução dos testes revelou erros de sintaxe causados por quebras de linha inseridas incorretamente e os novos testes ficaram inicialmente fora da classe de testes.

**Correção:** As quebras de linha foram corrigidas, os testes foram colocados dentro da classe `unittest` e a compilação e os testes foram executados novamente.

## Reflexão
A Inteligência Artificial ajudou a rever a estrutura do programa e a identificar melhorias que poderiam tornar a aplicação mais completa. Também foi útil para sugerir funções novas e organizar a documentação. No entanto, as sugestões não foram aceites sem verificação. Foi necessário analisar os ficheiros, integrar as alterações e executar os testes. Durante esse processo surgiram erros de sintaxe que tiveram de ser corrigidos. A IA não substitui a compreensão do código nem os testes reais. A autora deve conseguir explicar as funções, os cálculos, o armazenamento em JSON e as decisões tomadas no projeto.


### 5. Novos módulos solicitados
**Pedido:** AMelhorar a gestão da oficina, incluindo a gestão de viaturas, catálogo de peças e serviços, orçamentos, documentos e agenda de revisões.

**Resultado:** Foram desenvolvidas funcionalidades de gestão de veículos, catálogo de peças e serviços, orçamentos, documentos internos de estimativa e agenda de revisões. Os dados são guardados em ficheiros JSON.


### Melhoria da agenda de revisões
**Pedido:** Criar uma agenda onde seja possível indicar o dia, a matrícula da viatura e uma nota com o trabalho necessário.

**Implementação:** A agenda passou a permitir criar marcações com data, matrícula e nota; consultar por ordem cronológica; marcar uma revisão como realizada; e eliminar marcações. As alterações ficam guardadas no ficheiro de dados do programa.
