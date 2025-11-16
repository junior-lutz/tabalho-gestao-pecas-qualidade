# Sistema de Controle de Produção e Qualidade

## Contexto
Você foi convidado por uma empresa do setor industrial para prototipar uma solução de automação digital que auxilie no controle de produção e qualidade das peças fabricadas em sua linha de montagem. Atualmente, o processo de inspeção é feito manualmente, o que gera atrasos, falhas de conferência e aumento no custo de operação.

## Objetivo
Desenvolver em Python um sistema lógico capaz de:
- Receber os dados de cada peça produzida (id, peso, cor e comprimento).
- Avaliar automaticamente se a peça está aprovada ou reprovada, de acordo com critérios de qualidade pré-definidos:
  - Peso entre 95g e 105g
  - Cor azul ou verde
  - Comprimento entre 10cm e 20cm
- Armazenar as peças aprovadas em caixas de capacidade limitada (10 peças por caixa).
- Fechar a caixa quando atingir a capacidade máxima e iniciar uma nova.
- Gerar relatórios consolidados com:
  - Total de peças aprovadas
  - Total de peças reprovadas e o motivo da reprovação
  - Quantidade de caixas utilizadas

## Como funciona
O sistema solicita ao usuário os dados de cada peça fabricada, realiza a validação automática dos critérios de qualidade e armazena as peças aprovadas em caixas. Quando uma caixa atinge 10 peças, ela é fechada e uma nova caixa é criada. O sistema também permite visualizar relatórios detalhados sobre o processo de produção e qualidade.


## Requisitos
- Python 3.10 ou superior

## Como executar
1. Certifique-se de ter o Python instalado (recomendado: Python 3.10+).
2. Abra o terminal na pasta do projeto.
3. Execute o comando abaixo:

```bash
python sistema_pecas.py
```

4. Siga as instruções do menu para cadastrar peças, visualizar relatórios e estatísticas.

## Estrutura do projeto
- `sistema_pecas.py`: Código principal do sistema.

## Relatórios gerados
- Total de peças processadas
- Total de peças aprovadas
- Total de peças reprovadas e motivos
- Quantidade de caixas utilizadas

