# Ingressos

Aplicação web de venda de ingressos para eventos, com pagamento por PIX integrado ao gateway **Juntos Se Faz** em ambiente de testes.

## Objetivo

Permitir que um organizador cadastre eventos e lotes de ingressos, e que compradores escolham um evento, gerem um PIX, acompanhem o status do pagamento e recebam os códigos dos ingressos.

## Funcionalidades

**Comprador**

- Criação de conta, login e logout.
- Lista de eventos futuros, com o menor preço disponível, e página de cada evento.
- Compra de 1 a 10 ingressos por pedido, com geração do PIX copia e cola.
- Confirmação ou cancelamento do pedido pendente.
- Códigos dos ingressos após o pagamento.
- Histórico em "Meus pedidos".

**Administrador** (usuários com `is_staff`)

- Cadastro, edição e exclusão de eventos.
- Cadastro, edição e exclusão de lotes de ingressos.
- Consulta de pedidos, ingressos e pagamentos no Django Admin (somente leitura).

**Regras de negócio**

- O pedido pendente reserva os ingressos no lote. Se for cancelado, falhar ou expirar, eles voltam ao estoque.
- O preço é copiado para o pedido no momento da compra; alterar o lote não muda pedidos antigos.
- Preço mínimo de R$ 5,00 por ingresso.
- Eventos encerrados não vendem ingressos, e eventos inativos não aparecem para os compradores.
- Eventos e lotes que já têm pedidos não podem ser excluídos.

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Back-end | Python 3.15 e Django |
| Banco de dados | PostgreSQL |
| Front-end | Templates do Django, Bootstrap 5, Bootstrap Icons, jQuery e JavaScript |
| Integração | `requests` |
| Ambiente | Docker e Docker Compose |

### Organização do código

```
accounts/   autenticação e controle de acesso
events/     eventos e lotes de ingressos
orders/     pedidos, ingressos e regras de estoque (services.py)
payments/   cliente do gateway (gateway.py) e regras de pagamento (services.py)
tickets/    configurações e classes base do projeto
templates/  telas
static/     CSS, JavaScript e bibliotecas
```

As views tratam a requisição, os forms validam a entrada e os services concentram as regras de negócio. O `gateway.py` só conversa com a API externa e não conhece pedidos nem o banco de dados.

## Entidades

```mermaid
erDiagram
    User ||--o{ Order : "faz"
    Event ||--o{ TicketBatch : "possui"
    TicketBatch ||--o{ Order : "é vendido em"
    Order ||--o{ Ticket : "gera"
    Order ||--o| Payment : "é pago por"
```

O usuário é o `User` padrão do Django. As demais entidades herdam de `BaseModel` ([tickets/models.py](tickets/models.py)), que acrescenta:

| Campo | Descrição |
|---|---|
| `uuid` | Identificador público, único e não editável |
| `created_at` | Data de criação |
| `updated_at` | Data da última alteração |

### Event (evento)

Evento cadastrado pelo administrador ([events/models.py](events/models.py)).

| Campo | Descrição |
|---|---|
| `name` | Nome do evento |
| `description` | Descrição (opcional) |
| `image` | Imagem de divulgação (opcional) |
| `venue` | Local |
| `starts_at` | Data e hora de início |
| `is_active` | Define se o evento aparece para os compradores |

### TicketBatch (lote de ingressos)

Lote com preço e estoque próprios ([events/models.py](events/models.py)). Um evento pode ter vários lotes, com nomes diferentes entre si.

| Campo | Descrição |
|---|---|
| `event` | Evento ao qual o lote pertence |
| `name` | Nome do lote, único dentro do evento |
| `price` | Preço do ingresso, no mínimo R$ 5,00 |
| `quantity_total` | Quantidade colocada à venda |
| `quantity_sold` | Quantidade vendida ou reservada por pedidos pendentes |
| `is_active` | Define se o lote está à venda |

A quantidade disponível não é gravada no banco: a propriedade `quantity_available` calcula `quantity_total - quantity_sold`.

### Order (pedido)

Compra de ingressos de um único lote ([orders/models.py](orders/models.py)).

| Campo | Descrição |
|---|---|
| `user` | Comprador |
| `ticket_batch` | Lote comprado |
| `quantity` | De 1 a 10 ingressos |
| `unit_price` | Preço do ingresso no momento da compra |
| `total_amount` | `unit_price` multiplicado por `quantity` |
| `status` | Pendente (inicial), Pago, Cancelado, Expirado ou Falhou |

Um pedido nasce pendente e só muda de status uma vez: para pago ou para um dos encerramentos sem pagamento.

### Ticket (ingresso)

Uma entrada individual, emitida quando o pedido é pago ([orders/models.py](orders/models.py)). Um pedido de 3 ingressos gera 3 registros.

| Campo | Descrição |
|---|---|
| `order` | Pedido que gerou o ingresso |
| `uuid` | Herdado do `BaseModel`, é o código do ingresso |

### Payment (pagamento)

Cobrança PIX de um pedido no gateway ([payments/models.py](payments/models.py)). Cada pedido tem no máximo um pagamento, e nenhum quando a geração do PIX falha.

| Campo | Descrição |
|---|---|
| `order` | Pedido cobrado |
| `amount` | Valor da cobrança |
| `method` | Método de pagamento (apenas PIX) |
| `status` | Pendente (inicial), Aprovado, Recusado, Cancelado, Expirado ou Falhou |
| `gateway_id` | Identificador do pagamento no gateway |
| `pix_code` | Código PIX copia e cola |
| `raw_response` | Última resposta do gateway que criou ou finalizou o pagamento, em JSON |

## Execução local

Pré-requisitos: Git, Docker e Docker Compose. As portas 8000 e 5432 precisam estar livres.

```bash
git clone https://github.com/ThyagoThayllan/tickets.git
cd tickets
cp .env.example .env
```

Preencha `JUNTOS_SE_FAZ_API_KEY` no arquivo `.env` e suba os containers:

```bash
docker compose up --build
```

As migrações são aplicadas automaticamente. Em outro terminal, crie o usuário administrador:

```bash
docker compose exec web python manage.py createsuperuser
```

Acesse:

- Aplicação: http://localhost:8000
- Django Admin: http://localhost:8000/admin/

O banco começa vazio. Entre com o administrador, abra **Gerenciar eventos**, cadastre um evento com data futura e ao menos um lote.

## Variáveis de ambiente

| Variável | Descrição | Exemplo |
|---|---|---|
| `SECRET_KEY` | Chave secreta do Django | gere com `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DEBUG` | `1` para desenvolvimento, `0` para desativar | `1` |
| `ALLOWED_HOSTS` | Hosts aceitos, separados por vírgula | `localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS` | Origens confiáveis para CSRF | `http://localhost:8000` |
| `POSTGRES_DB` | Nome do banco | `tickets` |
| `POSTGRES_USER` | Usuário do banco | `tickets` |
| `POSTGRES_PASSWORD` | Senha do banco | `tickets` |
| `JUNTOS_SE_FAZ_API_URL` | URL base da API do gateway, sem barra no final | `https://www.juntosefaz.com.br/gateway/api/v1` |
| `JUNTOS_SE_FAZ_API_KEY` | Chave de acesso da API do gateway | não versionada |

Após alterar o `.env`, recrie o container com `docker compose up --build`.

## Gateway de pagamento

Gateway escolhido: **Juntos Se Faz** ([documentação](https://www.juntosefaz.com.br/gateway/docs)), em ambiente de testes, sem movimentação de dinheiro real.

### Chamadas realizadas

Todas usam `POST`, autenticação `Authorization: Bearer <chave>` e tempo limite de 10 segundos.

| Momento | Endpoint | Corpo |
|---|---|---|
| Compra | `/pix` | `amount`, `currency` (`BRL`) e `reference` (UUID do pedido) |
| Confirmar pagamento | `/pix/{id}/approve` | - |
| Cancelar pedido | `/pix/{id}/cancel` | - |

### Fluxo

1. O comprador clica em **Comprar**. O pedido é criado como pendente e os ingressos são reservados.
2. A aplicação solicita o PIX ao gateway e salva o identificador, o código copia e cola e a resposta recebida.
3. Se a geração falhar, o pedido é marcado como "Falhou" e os ingressos voltam ao estoque.
4. Na tela do pedido, o comprador confirma ou cancela.
5. A resposta do gateway atualiza o pagamento e o pedido. Se aprovado, os ingressos são emitidos.

| Status no gateway | Pagamento | Pedido |
|---|---|---|
| `pending` | Pendente | Pendente |
| `approved` | Aprovado | Pago |
| `cancelled` | Cancelado | Cancelado |
| `declined` | Recusado | Falhou |
| `expired` | Expirado | Expirado |
| `failed` | Falhou | Falhou |

Como o ambiente de testes não tem um pagador real, o botão **Confirmar pagamento** chama o endpoint de aprovação para completar o fluxo. Em produção, a confirmação deveria vir do gateway, nunca de uma ação do comprador.

O gateway de testes não guarda os pagamentos, por isso **o banco local é a fonte da verdade** sobre o status.

## API

### Consultar o status do pagamento

`GET /pedidos/<uuid>/status/`

Devolve em JSON o status do pedido e do pagamento. O `<uuid>` é o do pedido, o mesmo que aparece no endereço da tela dele.

A consulta exige login, pela mesma sessão do site, e cada usuário só consulta os próprios pedidos.

Resposta `200`:

```json
{
    "order": "7c51d5ab-40ef-4088-b49c-574f246d8ac4",
    "status": "Pendente",
    "total_amount": "100.00",
    "payment": {
        "status": "Pendente",
        "pix_code": "código copia e cola"
    }
}
```

`payment` é `null` quando o PIX não pôde ser gerado.

| Erro | Motivo |
|---|---|
| `403` | Usuário sem login |
| `404` | Pedido inexistente ou de outro usuário |

Para testar no Postman, faça login no navegador, copie o cookie `sessionid` e envie o cabeçalho `Cookie: sessionid=<valor>`.

## Segurança e validação

- Credenciais apenas em variáveis de ambiente; o `.env` não é versionado.
- Proteção CSRF em todos os formulários.
- Cada usuário só acessa os próprios pedidos; a gestão de eventos exige administrador.
- Preço e total são calculados no servidor, a partir do lote.
- Bloqueio de linha no banco (`select_for_update`) e transações para evitar venda acima do estoque.
- Restrições também no banco: preço mínimo, quantidade por pedido e vendidos menor ou igual ao total.
- UUIDs nas URLs, no lugar de IDs sequenciais.

## Limitações conhecidas

- O código PIX do ambiente de testes não pode ser pago em um banco, e não há QR Code.
- Não há webhook: o formato dos dados enviados pelo gateway não está descrito na documentação.
- Pedidos pendentes não expiram sozinhos e seguram o estoque até serem confirmados ou cancelados.
- O projeto ainda não tem testes automatizados no repositório, e a concorrência na compra não foi testada sob carga.
- A configuração é de desenvolvimento (`runserver`), não de produção.

## Uso de inteligência artificial

### Ferramenta

**Claude Code**, usado no editor VS Code.

### Etapas e finalidade

| Etapa | Como a IA foi usada |
|---|---|
| Planejamento | Leitura do enunciado e plano de ação com a divisão em etapas |
| Ambiente e modelagem | Apoio na configuração do Docker e discussão sobre models, admin e migrações |
| Desenvolvimento | Geração de código, em partes, e correção de erros |
| Integração | Leitura da documentação do gateway e implementação do cliente e das regras de pagamento |
| Verificação | Scripts temporários de teste |
| Identidade visual | Redesenho das telas com Bootstrap e CSS, guiado por uma [Skill](.claude/skills/design-airbnb/SKILL.md) de design inspirada no Airbnb |

### Revisão, validação e testes

- O desenvolvimento foi feito em etapas, com revisão do código antes de seguir.
- Todas as tecnologias utilizadas, assim como as decisões de arquitetura e os padrões, foram escolhas minhas: views com `View` e `TemplateView`, services apenas para regras de negócio, formulários sem `ModelForm`, sem Django REST Framework e a preferência por soluções simples.
- Revisei todo o código gerado e, quando não concordei, solicitei alterações ou reescrevi e refatorei trechos.
- As migrações e os commits foram executados por mim.
- Testei manualmente as funcionalidades no navegador e a consulta da API no Postman.
