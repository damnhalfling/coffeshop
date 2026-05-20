# Requirements Document

## Introdução

Aplicação frontend em React para o sistema de gerenciamento de pedidos de uma cafeteria. O frontend consome a API REST existente (FastAPI) e oferece interfaces para clientes navegarem no cardápio e realizarem pedidos, e para gerentes acompanharem e atualizarem o status dos pedidos. A aplicação utiliza autenticação JWT com dois perfis de acesso: cliente e gerente.

## Glossário

- **App**: A aplicação frontend React para gerenciamento de pedidos da cafeteria
- **Cliente**: Usuário com perfil limitado que pode visualizar o cardápio e realizar pedidos
- **Gerente**: Usuário com perfil completo que pode realizar todas as ações, incluindo atualização de status de pedidos
- **Cardápio**: Lista completa de produtos disponíveis com suas variações e preços
- **Produto**: Item do cardápio disponível para compra (ex: Latte, Espresso, Donuts)
- **Variação**: Opção de personalização de um produto que pode alterar o preço (ex: Pumpkin Spice, Double Shot)
- **Pedido**: Conjunto de um ou mais itens selecionados por um cliente, com status e preço total
- **Item_Pedido**: Um produto com variação selecionada dentro de um pedido
- **Status_Pedido**: Um dos quatro estados sequenciais: waiting, preparation, ready, delivered
- **JWT**: JSON Web Token utilizado para autenticação, contendo o perfil do usuário no payload
- **API**: A API REST backend em FastAPI que o frontend consome (http://localhost:8000)
- **Carrinho**: Coleção temporária de itens selecionados pelo cliente antes de confirmar o pedido
- **Tela_Login**: Interface onde o usuário insere suas credenciais ou token para autenticação
- **Tela_Cardápio**: Interface que exibe todos os produtos e variações disponíveis
- **Tela_Pedidos**: Interface que exibe o histórico e status dos pedidos
- **Painel_Gerente**: Interface exclusiva para gerentes atualizarem status de pedidos

## Requisitos

### Requisito 1: Autenticação e Controle de Acesso

**User Story:** Como usuário, eu quero fazer login na aplicação com meu token JWT, para que eu possa acessar as funcionalidades de acordo com meu perfil.

#### Critérios de Aceitação

1. THE App SHALL exibir a Tela_Login quando o usuário não possuir um JWT válido armazenado
2. WHEN o usuário submeter um token JWT na Tela_Login, THE App SHALL armazenar o token no localStorage do navegador
3. WHEN o token JWT for armazenado, THE App SHALL decodificar o payload para extrair o perfil (customer ou manager)
4. WHEN o perfil extraído for "manager", THE App SHALL exibir o Painel_Gerente na navegação
5. WHEN o perfil extraído for "customer", THE App SHALL ocultar o Painel_Gerente da navegação
6. WHEN a API retornar status 401 em qualquer requisição, THE App SHALL remover o token armazenado e redirecionar o usuário para a Tela_Login
7. WHEN o usuário clicar no botão de logout, THE App SHALL remover o token do localStorage e redirecionar para a Tela_Login
8. THE App SHALL incluir o header "Authorization: Bearer {token}" em todas as requisições à API

### Requisito 2: Visualização do Cardápio

**User Story:** Como cliente, eu quero visualizar o cardápio completo com produtos, variações e preços, para que eu possa escolher o que desejo pedir.

#### Critérios de Aceitação

1. WHEN o usuário navegar para a Tela_Cardápio, THE App SHALL fazer uma requisição GET /menu à API
2. THE App SHALL exibir todos os produtos retornados pela API com seus respectivos nomes
3. THE App SHALL exibir o preço base de cada produto formatado em dólares (ex: $4.00)
4. THE App SHALL exibir todas as variações disponíveis para cada produto
5. THE App SHALL exibir a alteração de preço de cada variação (ex: +$0.50)
6. THE App SHALL exibir o preço final calculado para cada variação (base_price + price_change)
7. IF a requisição GET /menu falhar, THEN THE App SHALL exibir uma mensagem de erro informativa ao usuário
8. WHILE a requisição GET /menu estiver em andamento, THE App SHALL exibir um indicador de carregamento

### Requisito 3: Carrinho de Compras

**User Story:** Como cliente, eu quero adicionar itens ao carrinho antes de finalizar o pedido, para que eu possa revisar minha seleção e o total antes de confirmar.

#### Critérios de Aceitação

1. WHEN o usuário selecionar um produto e uma variação na Tela_Cardápio, THE App SHALL adicionar o Item_Pedido ao Carrinho
2. THE App SHALL exibir a quantidade de itens no Carrinho em um indicador visível na interface
3. THE App SHALL exibir a lista de itens no Carrinho com produto, variação e preço individual
4. THE App SHALL calcular e exibir o preço total do Carrinho como a soma dos preços individuais dos itens
5. WHEN o usuário remover um item do Carrinho, THE App SHALL recalcular o preço total
6. WHEN o Carrinho estiver vazio, THE App SHALL desabilitar o botão de finalizar pedido
7. THE App SHALL permitir que o usuário adicione múltiplos itens do mesmo produto e variação ao Carrinho

### Requisito 4: Criação de Pedido

**User Story:** Como cliente, eu quero finalizar meu pedido enviando os itens do carrinho para a API, para que meu pedido seja processado e o pagamento realizado.

#### Critérios de Aceitação

1. WHEN o usuário clicar no botão de finalizar pedido, THE App SHALL enviar uma requisição POST /orders à API com a lista de itens do Carrinho
2. WHEN a API retornar status 201, THE App SHALL exibir uma mensagem de sucesso com o ID do pedido criado
3. WHEN a API retornar status 201, THE App SHALL limpar o Carrinho
4. IF a API retornar um erro (status 400 ou 502), THEN THE App SHALL exibir a mensagem de erro retornada pela API ao usuário
5. WHILE a requisição POST /orders estiver em andamento, THE App SHALL desabilitar o botão de finalizar pedido e exibir um indicador de carregamento
6. WHEN o pedido for criado com sucesso, THE App SHALL redirecionar o usuário para a Tela_Pedidos exibindo o pedido recém-criado

### Requisito 5: Visualização de Pedidos

**User Story:** Como usuário, eu quero visualizar os detalhes dos meus pedidos, para que eu possa acompanhar o status e conferir os itens.

#### Critérios de Aceitação

1. WHEN o usuário navegar para a Tela_Pedidos, THE App SHALL exibir a lista de pedidos realizados
2. THE App SHALL exibir para cada pedido: ID, status atual, preço total e data de criação
3. WHEN o usuário selecionar um pedido da lista, THE App SHALL fazer uma requisição GET /orders/{id} à API
4. THE App SHALL exibir os detalhes do pedido incluindo todos os itens com produto, variação e preço individual
5. THE App SHALL exibir o status do pedido com indicação visual diferenciada para cada estado (waiting, preparation, ready, delivered)
6. IF a requisição GET /orders/{id} retornar status 404, THEN THE App SHALL exibir uma mensagem informando que o pedido não foi encontrado
7. WHILE a requisição estiver em andamento, THE App SHALL exibir um indicador de carregamento

### Requisito 6: Gerenciamento de Status (Gerente)

**User Story:** Como gerente, eu quero avançar o status dos pedidos, para que a equipe e os clientes possam acompanhar o progresso.

#### Critérios de Aceitação

1. WHEN o perfil do usuário for "manager", THE App SHALL exibir o Painel_Gerente com a lista de pedidos pendentes
2. THE App SHALL exibir um botão "Avançar Status" para cada pedido que não esteja no estado "delivered"
3. WHEN o gerente clicar em "Avançar Status", THE App SHALL enviar uma requisição PATCH /orders/{id}/status à API
4. WHEN a API retornar sucesso, THE App SHALL atualizar o status exibido do pedido na interface
5. IF a API retornar status 400, THEN THE App SHALL exibir a mensagem de erro (ex: pedido já entregue)
6. WHEN um pedido atingir o status "delivered", THE App SHALL ocultar o botão "Avançar Status" para aquele pedido
7. THE App SHALL exibir a sequência de status como indicador visual: waiting → preparation → ready → delivered

### Requisito 7: Tratamento de Erros e Feedback

**User Story:** Como usuário, eu quero receber feedback claro sobre o resultado das minhas ações, para que eu saiba se a operação foi bem-sucedida ou se houve algum problema.

#### Critérios de Aceitação

1. WHEN a API retornar um erro com campo "error" no corpo da resposta, THE App SHALL exibir essa mensagem ao usuário em um componente de notificação visível
2. IF a conexão com a API falhar (erro de rede), THEN THE App SHALL exibir uma mensagem informando que não foi possível conectar ao servidor
3. THE App SHALL exibir indicadores de carregamento durante todas as requisições à API
4. WHEN uma operação for concluída com sucesso, THE App SHALL exibir uma notificação de sucesso temporária
5. THE App SHALL permitir que o usuário feche manualmente as notificações de erro

### Requisito 8: Navegação e Layout

**User Story:** Como usuário, eu quero navegar facilmente entre as diferentes seções da aplicação, para que eu possa acessar o cardápio, carrinho e pedidos de forma intuitiva.

#### Critérios de Aceitação

1. THE App SHALL exibir uma barra de navegação com links para: Cardápio, Carrinho, Pedidos
2. WHEN o perfil do usuário for "manager", THE App SHALL exibir um link adicional para o Painel_Gerente na navegação
3. THE App SHALL destacar visualmente o link da página ativa na navegação
4. THE App SHALL ser responsiva e funcionar adequadamente em telas de desktop e dispositivos móveis
5. THE App SHALL utilizar roteamento client-side para navegação sem recarregamento de página

