# V-Discovery — Arquitetura e funcionamento

## Objetivo

O V-Discovery pesquisa definidas em determinados sites a partir de uma frase em linguagem natural. Converte a frase em filtros estruturados, executa os conectores aplicáveis e devolve os anúncios encontrados por cada fonte.

Atualmente existem dois conectores ativos:

- **Standvirtual**
- **OLX Portugal**

## Fluxo principal

```mermaid
flowchart TD
    A["main.py\nPedido do utilizador"] --> B["DiscoveryEngine"]
    B --> C["PromptInterpreter\nLLM → VehicleFilters"]
    C --> D["DiscoveryPlanner\nDiscoveryPlan"]
    D --> E["ConnectorRegistry"]
    E --> F["StandvirtualConnector"]
    E --> G["OlxConnector"]
    F --> H["SearchResult"]
    G --> I["SearchResult"]
    H --> J["DiscoveryResult agregado"]
    I --> J
    J --> K["main.py\nResumo na consola"]
```

### 1. Entrada

`main.py` apresenta uma consola interativa. Cada pesquisa cria um `SearchRequest` com o texto introduzido pelo utilizador.

Exemplo:

```text
Mercedes ML, nacional, Diesel, menos de 300000 km, menos de 8000 €
```

### 2. Interpretação e planeamento

`PromptInterpreter` envia o pedido ao LLM e valida a resposta como `VehicleFilters`. Os filtros suportados são:

- marca e modelo;
- preço mínimo e máximo;
- ano mínimo e máximo;
- quilometragem mínima e máxima;
- combustível, caixa, tipo de carroçaria e cor;
- origem nacional/importado;
- localização.

`DiscoveryPlanner` combina os filtros e a frase original num `DiscoveryPlan`. O domínio atual é `MARKETPLACE`.

### 3. Seleção de conectores

`ConnectorRegistry` regista os conectores ativos e devolve os que pertencem ao domínio do plano. Cada conector devolve um `SearchResult`; o motor agrega-os num `DiscoveryResult`.

Se um conector falhar, o motor comunica o erro e continua com os restantes.

## Componentes partilhados

```text
connectors/
├── base.py                         Contrato base de um conector
├── marketplace/
│   └── marketplace_connector.py    Fluxo HTTP comum para marketplaces
├── olx/
│   ├── connector.py
│   ├── urls.py
│   └── parsers/
│       ├── search_parser.py
│       └── detail_parser.py
└── standvirtual/
    ├── connector.py
    ├── urls.py
    ├── filter_mapper.py
    └── parsers/
        ├── search_parser.py
        └── detail_parser.py
```

`MarketplaceConnector` disponibiliza o fluxo HTTP genérico: constrói a URL, obtém a pesquisa com `Downloader`, interpreta a lista e enriquece cada anúncio através do detalhe. O `Downloader` usa `httpx` com redirecionamentos; perante uma falha HTTP, pode tentar Playwright como fallback.

`VehicleListing` é o modelo comum de anúncio. Inclui informação base (fonte, ID público, título, URL, preço, moeda, localização, descrição e imagem) e campos de veículo (marca, modelo, ano, km, combustível, caixa, potência, cilindrada, portas, lugares, cor e origem).

## Standvirtual

```mermaid
flowchart LR
    A["DiscoveryPlan"] --> B["StandvirtualUrlBuilder"]
    B --> C["Downloader"]
    C --> D["StandvirtualSearchParser"]
    D --> E["StandvirtualDetailParser"]
    E --> F["SearchResult"]
```

1. `StandvirtualUrlBuilder` converte os filtros suportados em URL e parâmetros de pesquisa do Standvirtual.
2. `StandvirtualSearchParser` identifica os cartões de anúncios.
3. `StandvirtualDetailParser` enriquece cada `VehicleListing` com a página de detalhe.

## OLX Portugal

O OLX usa um fluxo próprio porque pedidos HTTP diretos às páginas de detalhe podem ser incompletos ou bloqueados.

```mermaid
flowchart LR
    A["DiscoveryPlan"] --> B["OlxUrlBuilder"]
    B --> C["Downloader\nPágina de pesquisa"]
    C --> D["OlxSearchParser\nURLs e títulos"]
    D --> E["Deduplicação\nURL sem search_reason"]
    E --> F["OlxDetailParser\nPlaywright"]
    F --> G["JSON-LD Vehicle + campos visíveis"]
    G --> H["Filtros pós-detalhe"]
    H --> I["SearchResult"]
```

### Pesquisa OLX

`OlxSearchParser` descobre URLs de anúncios a partir do HTML da pesquisa. Nesta fase, título e imagem são apenas dados preliminares; preço, km e origem não são tratados como fiáveis. A URL é canonizada sem parâmetros como `search_reason`, evitando processar um anúncio promovido e orgânico duas vezes.

### Detalhe OLX

`OlxDetailParser` abre a página individual com Playwright e atualiza o anúncio com a informação real. A prioridade é:

1. JSON-LD do objeto `Vehicle` para título, marca, modelo, preço, moeda, descrição, imagem, ano e localização;
2. campos visíveis do anúncio para quilometragem, combustível, caixa, potência, cilindrada, portas, lugares, cor e origem;
3. fallbacks de HTML apenas quando um campo não está disponível acima.

O ID público do URL OLX é preservado para deduplicação. O `sku` numérico do JSON-LD é um identificador interno e não o substitui.

### Filtros pós-detalhe OLX

Depois de enriquecer cada anúncio, `OlxConnector` aplica aos dados reais:

- preço;
- ano;
- quilometragem;
- combustível;
- caixa;
- cor;
- nacional/importado;
- localização.

Quando existe um filtro, um valor ausente não é aceite. Por exemplo, numa pesquisa por veículos nacionais, um anúncio com `national=None` é excluído; um anúncio com `Origem: Importado` é igualmente excluído.

## Saída

`main.py` mostra apenas o resumo final: número de conectores, número total de anúncios e, por conector, título, preço e URL de cada anúncio. As mensagens de diagnóstico de parsers, URLs e Playwright não fazem parte do output normal.

## Limitações atuais

- O enriquecimento OLX abre um browser Playwright por anúncio; é correto, mas pode tornar pesquisas grandes mais lentas.
- Alguns campos do OLX são opcionais. A ausência de potência, cor ou origem no anúncio resulta em `None`; o sistema não infere esses valores.
- O Standvirtual segue o fluxo genérico e a validação pós-detalhe específica do OLX ainda não é partilhada por todos os conectores.
- O resultado depende dos anúncios disponíveis no momento da pesquisa e das políticas de acesso de cada marketplace.

## Ficheiros principais

| Área | Ficheiros |
| --- | --- |
| Consola | `main.py` |
| Orquestração | `core/discovery_engine.py`, `core/discovery_planner.py`, `core/registry.py` |
| Interpretação | `ai/interpreter.py`, `models/filters/vehicle_filter.py` |
| Modelo de anúncio | `models/base_listing.py`, `models/vehicle_listing.py` |
| OLX | `connectors/olx/connector.py`, `connectors/olx/urls.py`, `connectors/olx/parsers/` |
| Standvirtual | `connectors/standvirtual/connector.py`, `connectors/standvirtual/urls.py`, `connectors/standvirtual/parsers/` |

## Monitorização contínua e notificações

O V-Discovery suporta agora um modo de monitorização (`--watch`) sem alterar o
fluxo de pesquisa normal. Os anúncios encontrados são registados numa base
SQLite (`data/v_discovery.db`) e identificados pela combinação `source +
external_id`.

Por defeito, a primeira execução apenas cria o histórico, evitando um email
com todos os anúncios já existentes. Nas execuções seguintes, apenas anúncios
que ainda não constavam do histórico são candidatos a notificação.

Exemplo:

```powershell
python main.py --watch --query "Mercedes ML, nacional, menos de 300000 km" --interval 3600 --email
```

O intervalo é expresso em segundos. Para uma hora, usar `3600`; para 15
minutos, `900`.

A opção `--duration` limita a duração do processo:

```powershell
python main.py --watch --query "Mercedes ML, nacional" --interval 3600 --duration 86400 --email
```

A opção `--notify-initial` altera o comportamento da primeira execução e envia
os anúncios encontrados logo no primeiro ciclo.

### SMTP

As credenciais de email ficam no `.env` e nunca devem ser colocadas no código.
Para Gmail, usar uma App Password com 2FA:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=itlabtechnical@gmail.com
SMTP_PASSWORD=...
SMTP_STARTTLS=true
SMTP_SSL=false
EMAIL_FROM=itlabtechnical@gmail.com
EMAIL_TO=destino@example.com
```

O histórico é persistente entre reinícios do V-Discovery. Se um envio de email
falhar, os anúncios permanecem pendentes e podem ser reenviados no ciclo
seguinte.
