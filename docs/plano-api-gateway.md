# Plano: API Gateway do FCG (YARP vs Azure API Management)

> Rascunho de planejamento. Os requisitos exatos da Fase 3 devem ser confirmados contra o enunciado (PDF ainda não recebido).

## Objetivo
Um ponto único de entrada para os clientes, escondendo Users e Catalog. Payments e Notifications são workers (só `/health/*`, sem API pública) e **não** são expostos.

## Rotas dos serviços (lidas dos controllers)
| Prefixo público | Destino | Auth | Observação |
|---|---|---|---|
| `POST /api/v1/auth/register`, `POST /api/v1/auth/login` | Users `:8080` | anônimo | rate limit já existe no Users |
| `/api/v1/me` (GET, PATCH), `PATCH /api/v1/me/password` | Users | JWT | |
| `/api/v1/admin/users/**` | Users | JWT + papel admin | GET, `PATCH {id}/status`, `DELETE {id}` |
| `/api/v1/games/**` | Catalog `:8080` | GET anônimo/JWT conforme o serviço; escrita admin | inclui `/{gameId}/promotions` |
| `/api/v1/me/library/**`, `/api/v1/me/orders/**` | Catalog | JWT | `POST /me/library` inicia a compra (assíncrona) |

Atenção: `/api/v1/me` (Users) e `/api/v1/me/library|orders` (Catalog) compartilham o prefixo. A regra mais específica (`/api/v1/me/library`, `/api/v1/me/orders`) deve vencer; no YARP a ordem por `Order`/especificidade do path resolve, no APIM use operações separadas por API.

Health: `/health/live` e `/health/ready` ficam **fora** do gateway (probes direto no pod/container).

## Opção A: YARP (reverse proxy em .NET)
- Novo projeto `FCG.Gateway` (ASP.NET Core + `Yarp.ReverseProxy`), config em `appsettings` (`Routes`/`Clusters`), imagem Docker própria, mesmo padrão de build/CI dos serviços.
- Prós: mesma stack, roda no compose e no k8s existentes, testável com `WebApplicationFactory`, custo zero, bom para a faculdade.
- Contras: nós operamos (HA, TLS, rate limit, cache); sem portal/portal de desenvolvedor.
- Cross-cutting no próprio gateway: validação do JWT (chave pública RS256 do Users, só leitura), `AddRateLimiter`, `CorrelationIdMiddleware` (já criado nos serviços) gerando/propagando `X-Correlation-Id` e `traceparent`, CORS, timeouts por cluster.
- Nota de dependência: o repo usa `packages.lock.json`; o pacote YARP precisa de lock gerado onde há SDK.

## Opção B: Azure API Management
- APIs importadas do OpenAPI (Swagger já habilitado via `Swagger:Enabled`), políticas XML: `validate-jwt`, `rate-limit-by-key`, `set-header` do correlation id, `retry`.
- Prós: gerenciado, observabilidade integrada (Application Insights), portal, versionamento.
- Contras: custo e tempo de provisionamento (tier Consumption/Developer), backends precisam de URL pública/VNet (AKS/Container Apps), mais difícil de rodar local.

## Recomendação
**YARP** para a entrega: roda local e no compose/k8s, cobre rotas, JWT, rate limit e correlação, e é versionado como código. Registrar APIM como evolução (ou como alternativa se o enunciado exigir recurso Azure gerenciado). Decisão final depois de ler o enunciado.

## Plano de implementação (YARP)
1. Criar repo/projeto `FCG.Gateway`; clusters `users` e `catalog` via variáveis (`USERS_URL`, `CATALOG_URL`).
2. Rotas da tabela acima, com `/api/v1/me/library` e `/api/v1/me/orders` antes de `/api/v1/me`.
3. JWT bearer (validação local da chave pública), rate limit, correlation id, timeouts; repassar `Authorization`.
4. Testes: roteamento por path, 401 sem token nas rotas protegidas, propagação de `X-Correlation-Id`/`traceparent` (servidores fake com `TestServer`).
5. Compose: serviço `gateway` na porta pública; portas dos serviços deixam de ser publicadas no host. K8s: Deployment + Service (+ Ingress).
6. CI no mesmo modelo do `ci.yml` dos serviços.

## Riscos
- Mudar o contrato de erro/ProblemDetails: o gateway deve repassar corpo e status sem reescrever.
- JWT duplicado: chave pública precisa ser distribuída sem expor a privada (sem secrets no repo).
