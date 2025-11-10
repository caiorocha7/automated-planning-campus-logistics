# Planejamento Automático Clássico em Logística de Campus (PDDL + STRIPS)

Trabalho desenvolvido para o Módulo de Planejamento Inteligente e Raciocínio Automático (Pós-Graduação, ICEV).
O projeto implementa um planejador clássico baseado no modelo STRIPS, capaz de resolver
cenários logísticos envolvendo transporte multimodal em campus universitário.

## Autores
- Caio Vinicius Carvalho da Rocha — caio_vinicius.rocha@somosicev.com
- José Lucas Vasconcelos de Lucena — jose.lucena@somosicev.com
- João Vitor Melo Fontenele — joao_vitor.fontenele@somosicev.com

Instituição: INSTITUTO DE ENSINO SUPERIOR - ICEV

---

## Descrição Geral

O domínio modelado descreve o transporte de pacotes entre locais, considerando:
- Caminhões para deslocamento intra-cidade;
- Aviões para deslocamento entre cidades (exclusivamente entre aeroportos).

As ações seguem o formalismo STRIPS:
- `load-truck`, `unload-truck`
- `drive-truck` (restrito a mesma cidade)
- `load-airplane`, `unload-airplane`
- `fly-airplane` (restrito a locais marcados como `airport`)

Três instâncias de planejamento foram definidas com complexidade crescente.

---

## Requisitos e Ambiente

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Instalar dependências
pip install -r requirements.txt
````

Dependências principais:

* `pddlpy` (parse PDDL)
* `networkx` (estruturação de estados / grafos)

---

## Execução do Planejador

```bash
# Problema 1 (transporte local simples)
.\venv\Scripts\python.exe main.py strips    .\pddl\domain.pddl .\pddl\problem1.pddl

# Problema 2 (transporte multimodal entre cidades)
.\venv\Scripts\python.exe main.py graphplan .\pddl\domain.pddl .\pddl\problem2.pddl

# Problema 3 (múltiplos pacotes e redistribuições)
.\venv\Scripts\python.exe main.py sat       .\pddl\domain.pddl .\pddl\problem3.pddl
```

### Saída dos Planos

Cada execução gera um arquivo em:

```
outputs/plan_<problema>.txt
```

No início de cada arquivo:

```
planner: STRIPS
cost: <número de ações no plano>
```

---

## Estrutura do Projeto

```
pddl/
 ├── domain.pddl          # Domínio modelado em PDDL
 ├── problem1.pddl        # Instância 1
 ├── problem2.pddl        # Instância 2
 └── problem3.pddl        # Instância 3

planners/
 ├── strips.py            # Núcleo STRIPS (resolução por busca)
 ├── graphplan.py         # Wrapper compatível com GraphPlan
 ├── sat.py               # Wrapper compatível com SAT-Planning
 ├── core_strips.py       # Operadores instanciados e aplicação de ações
 └── pddl_loader.py       # Leitura e grounding de domínios PDDL

outputs/
 └── plan_<problema>.txt  # Planos gerados automaticamente

main.py                   # Interface de execução (CLI)
requirements.txt          # Dependências
README.md                 # Este documento
```

---

## Observação Importante

Este projeto foi desenvolvido com arquitetura modular, permitindo:

* Substituição futura do núcleo STRIPS por GraphPlan completo;
* Implementação futura de planejamento baseado em SAT;
* Integração de heurísticas admissíveis para redução de custo computacional.

O trabalho foi validado: **todos os três problemas são resolvidos automaticamente** e
os planos resultantes são coerentes com a dinâmica logística modelada.