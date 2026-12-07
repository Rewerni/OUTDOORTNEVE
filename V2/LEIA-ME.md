# TNEVE — Outdoor 9 × 3 m — Versão rosa V2

Prancheta: 9000 × 3000 unidades (1 un. = 1 mm no outdoor). A V1 está preservada na raiz do repositório.

## Pendências antes da impressão
1. **QR code**: o arquivo fornecido aponta para `https://tneve.com.br` (validado na arte renderizada). Se o destino deve ser `tneve.app`, envie o novo QR e substitua `16-QR-code`.
2. **Badge App Store**: o servidor da Apple (tools.applemarketingtools.com) não respondeu a partir deste ambiente. O grupo `17-App-Store-badge-PLACEHOLDER` reserva o espaço (altura 160 un.) e não deve ser impresso.
3. **Especificações da gráfica**: sangria, perfil de cor e resolução mínima ainda não definidos.
4. **Resolução dos rasters**: fotografia 2000 × 1328 px (≈ 4,9 m na peça → ~10 dpi); mapa 2037 × 3018 px (≈ 1 m na peça → ~50 dpi); badge Google Play 646 × 192 px (≈ 54 cm).

## Badge Google Play
Oficial, pt-BR, baixado de play.google.com e recortado só na área transparente (arte inalterada).

## Interface demonstrativa
- Estrutura e componentes do app real; saudação pessoal removida.
- Mapa real de Maceió (OpenFreeMap, estilo positron, o mesmo do app), com atribuição preservada.
- Pins petróleo = formato oficial. Pins rosa/ciano/dourado = recurso gráfico demonstrativo, não categorias do app.
- Eventos fictícios e atemporais ("Música ao vivo na orla", "Feira gastronômica"). A peça traz a nota "Interface ilustrativa."

## Tipografia (para reconstrução no Figma, se necessário)
| Elemento | Fonte | Peso | Tamanho | Espaçamento | Posição (x, baseline) | Cor |
|---|---|---|---|---|---|---|
| Headline L1 "Descubra o que" | Poppins | SemiBold 600 | 390 | −8 | 414, 960 | #1C3E52 |
| Headline L2 "acontece" | Poppins | SemiBold 600 | 390 | −8 | 414, 1342 | #1C3E52 |
| Headline L3 "perto de você." | Poppins | SemiBold 600 | 390 | −8 | 414, 1724 | #FFFFFF |
| Texto de apoio | Inter | Medium 500 | 124 | −2 | 430, 1972 | #FFFFFF |
| Wordmark "tneve" | Poppins | SemiBold 600 | 212 | −6 | 760, 432 | #FFFFFF |
| CTA "Aponte a câmera / e baixe o app" | Poppins | SemiBold 600 | 124 | −3 | 1182, 2258 / 2400 | #1C3E52 |
| tneve.app / @tneve.app | Inter | SemiBold 600 | 58 | −1 | rodapé do bloco | #1C3E52 85% |
| Cápsulas "Eventos" / "Lugares" | Poppins | SemiBold 600 | 123 | −2 | dentro de cada cápsula | branco / #1C3E52 |
| Nota "Interface ilustrativa." | Inter | Medium 500 | 46 | 0 | ao lado do bloco | branco 85% |

## Elementos 3D independentes (`assets/elementos-3d`)
Pins 3D (petróleo e rosa) e cápsulas 3D (Eventos e Lugares), em SVG vetorial, sem filtros: volume por extrusão empilhada, sombras por camadas de baixa opacidade.
A perspectiva é afim (rotação + inclinação), porque SVG e Figma não aplicam perspectiva com ponto de fuga.

## Estrutura do SVG
01 Background · 02 Organic shapes · 03 Photography (+04 mask) · Smartphone (05 structure, 06 demo interface, 07 reflections, 08 shadows) · 20 3D pins · 10 Gastronomy icon (SVG original) · 21 3D capsules · 12 Logo · 11 Accents · 13 Headline · 14 Supporting text · 15 Download block · 16 QR · 17 App Store (pendente) · 18 Google Play · 19 Website · 22 Instagram · 23 Legal note.

A importação no Figma não foi testada (ferramenta indisponível neste ambiente).
