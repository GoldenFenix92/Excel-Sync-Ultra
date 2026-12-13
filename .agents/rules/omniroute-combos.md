---
name: omniroute-combos
description: Catalogo vigente de combos de OmniRoute, pool de proveedores, modelos gratuitos de OpenRouter y la flota de subagentes asociada.
trigger: always_on
---

# Catalogo de Combos OmniRoute

Entorno de inferencia: **OmniRoute** como proxy local (`http://localhost:20128/v1`,
provider `@opencode/ai/providers/openai-compatible`). Estado verificado el 2026-12-13.

## Combos reales (4)

| Combo | Estrategia | Pool de proveedores | Modelos | Especialidad |
|---|---|---|---|---|
| `ComboGratis` | `auto` | `nvidia`, `groq`, `openrouter` | 22 | Vision + general gratuito |
| `CodigoGratis` | `auto` | `nvidia`, `groq`, `openrouter` | 18 | Codigo gratuito |
| `PruebasRapidas` | `auto` | `groq`, `nvidia`, `openrouter` | 14 | Pruebas y baja latencia |
| `VisionGratis` | `auto` | `nvidia`, `groq`, `openrouter` | 9 | Vision / multimodal |

> `ComboGF` ya **no existe** en la instancia actual. No referenciarlo en cadenas de
> failover hasta que se vuelva a crear.

## Como forzar un combo

| Prefijo | Uso | Ejemplo |
|---|---|---|
| `omniroute-lossy/<combo>` | Combos personalizados | `omniroute-lossy/CodigoGratis` |
| `omniroute/auto` | Auto-seleccion global | `omniroute/auto` |
| `omniroute/auto/<perfil>` | Perfil automatico | `omniroute/auto/best-coding` |

El flag `omniroute chat --combo <nombre>` envia un parametro `combo` que algunos
proveedores (NVIDIA) rechazan con `400 Unsupported parameter(s): combo`. Para forzar un
combo usar `-m <combo>` o el ID `omniroute-lossy/<combo>` desde OpenCode.

## Perfiles `auto/*` utiles

`omniroute/auto/best-coding`, `auto/coding`, `auto/coding:reliable`, `auto/coding:fast`,
`auto/coding:free`, `auto/best-fast`, `auto/best-free`, `auto/best-reasoning`,
`auto/best-vision`, `auto/chat`, `auto/vision`, `auto/thrifty`.

## Modelos gratuitos de OpenRouter integrados

Los 12 modelos aptos para chat (se excluyeron `google/lyria-*`, que son generacion de
audio/imagen):

| Modelo | Capacidades | Contexto |
|---|---|---|
| `openrouter/free` | router automatico gratuito | 200K |
| `openrouter/meta/muse-ember-1.1:free` | vision, reasoning, tools | 1M |
| `openrouter/nvidia/nemotron-3.5-super-vl:free` | vision, reasoning, tools | 1M |
| `openrouter/nvidia/nemotron-3-ultra-550b-a55b:free` | reasoning, tools | 1M |
| `openrouter/nvidia/nemotron-3.5-lightning:free` | reasoning, tools | 1M |
| `openrouter/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | vision, reasoning, tools | 256K |
| `openrouter/google/gemma-4-26b-a4b-it:free` | vision, reasoning, tools | 262K |
| `openrouter/google/gemma-4-31b-it:free` | vision, reasoning, tools | 262K |
| `openrouter/recursive/flint-v1.1:free` | reasoning, tools (codigo) | 262K |
| `openrouter/~recursive/flint-latest:free` | reasoning, tools (codigo) | 262K |
| `openrouter/liquid/lfm-3-1.7b:free` | reasoning, tools (rapido) | 262K |
| `openrouter/scaledown/toolcall:free` | tools (tool-calling) | 1M |

Cada combo tiene su propio orden adaptado: codigo -> vision -> rapido. Los modelos se
actualizaron via API (`PATCH /api/combos/{id}`) con backup previo en
`~/.omniroute/backups/`.

## Flota de subagentes

| Subagente | Archivo | Modelo | Especialidad |
|---|---|---|---|
| `combo-gratis` | `.opencode/agents/combo-gratis.md` | `omniroute-lossy/ComboGratis` | General gratuito / multimodal |
| `codigo-gratis` | `.opencode/agents/codigo-gratis.md` | `omniroute-lossy/CodigoGratis` | Codigo gratuito |
| `codigo-complejo` | `.opencode/agents/codigo-complejo.md` | `omniroute/auto/best-coding` | Codigo complejo / refactor |
| `pruebas-rapidas` | `.opencode/agents/pruebas-rapidas.md` | `omniroute-lossy/PruebasRapidas` | Testing / smoke tests |
| `vision-gratis` | `.opencode/agents/vision-gratis.md` | `omniroute-lossy/VisionGratis` | Vision / diagramas |
| `revisor-calidad` | `.opencode/agents/revisor-calidad.md` | `omniroute/auto/coding:reliable` | Auditoria read-only |

## Verificacion del entorno

```bash
omniroute combo list --output json
omniroute test openrouter openrouter/free
omniroute chat "Responde solo: OK" -m PruebasRapidas --max-tokens 60 --no-history
```

## Reglas relacionadas

- `rules/autodelegation.md` - matriz de decision y failover.
- `rules/subagent-delegation.md` - criterios de delegacion.
- `rules/task-verification.md` - puertas pre/post tarea.
