# TNEVE — Outdoor 9 × 3 m — "O app para descobrir a cidade."

Versão independente. As versões anteriores (raiz, `V2/`, `V3/` e `Mapa/`) não foram alteradas.

## Conceito (interno, não aparece na peça)
A cidade ganha vida através do TNEVE. O celular está deitado sobre o mapa real de Maceió, na mesma perspectiva.
A tela funciona como uma janela para o mesmo trecho da cidade, e a linha da orla da Pajuçara continua de fora para dentro do aparelho.
Da tela saem um pin 3D e o card "Lugares". Trajetos pontilhados levam até a Ponta Verde (pin rosa, card "Eventos") e a Jatiúca (pin amarelo, card "Gastronomia").

## Arquivos
| Arquivo | Conteúdo |
| --- | --- |
| `TNEVE-Outdoor-Cidade-Preview.png` | 3000 × 1000 px |
| `TNEVE-Outdoor-Cidade-HQ.png` | 9000 × 3000 px (1 px por mm) |
| `TNEVE-Outdoor-Cidade-Editavel.svg` | Prancheta 9000 × 3000 un. (1 un. = 1 mm), imagens embutidas |
| `assets/mockup/` | Mockup frontal (2112 × 4378 px) e mockup em perspectiva, em PNG e SVG |
| `assets/interface/` | Interface demonstrativa em SVG, com textos editáveis e o cartão do mapa vazado |
| `assets/elementos-3d/` | Pins 3D (rosa, amarelo, ciano, petróleo), em PNG + SVG e versões `-alta`. Cards 3D (Eventos, Gastronomia, Lugares) em SVG vetorial + PNG |
| `assets/mapa/` | Mapa base, mapa da tela, mapa frontal, estilos, câmera e sombras |
| `assets/fotografias/` | Recortes dos cards e fotos de origem |
| `assets/figma-originais/` | QR code, badge Google Play, ícone e mockup do Figma |
| `fonte/` | Scripts que geram a peça |

## Grupos do SVG
- **Fundo e mapa:** `01-Fundo`, `02-Grafismos`, `03-Mapa` (sombra, borda, mapa raster com máscara, luz, rótulos dos bairros, atribuição)
- **Mapa e celular:** `04-Sombras-de-contato`, `05-Halos-no-mapa`, `06-Smartphone` (mapa da tela, aparelho em perspectiva, reflexo do vidro)
- **Elementos da cena:** `07-Localizacao-e-halos-na-tela`, `08-Trajetos`, `09-Pins-3D`, `10-Cards-de-experiencias`, `11-Nota-interface`
- **Lado esquerdo:** `12-Logo-oficial`, `13-Site-e-Instagram`, `14-Headline`, `15-QR-code`, `16-Instrucao-QR`, `17-Badges-oficiais`, `18-Acento-amarelo`

Os textos estão em Poppins e Inter e continuam editáveis: headline, instrução do QR, site, Instagram, rótulos, cards e notas.

## Resolução efetiva (no tamanho final)
| Elemento | Resolução |
| --- | --- |
| Mapa base | 6000 × 3000 px para 6 × 3 m, ou seja 1 px/mm. Renderizado direto dos vetores do OpenFreeMap |
| Mapa da tela | 1 px/mm |
| Celular em perspectiva | 1 px/mm. A interface foi renderizada em vetor a 2×; a moldura vem do mockup do Figma (1056 px de largura), ampliada |
| Pins 3D | 1 px/mm na peça; as versões `-alta` têm cerca de 1200 px de altura |
| Fotos dos cards | Eventos ≈ 2 px/mm, Gastronomia ≈ 1,2 px/mm, Lugares ≈ 1,4 px/mm |
| QR code | 2000 px em 808 mm, ou seja ≈ 2,5 px/mm |
| Sombras | 0,5 px/mm (difusas) |

## Verificações
- O SVG passou na verificação: XML válido, nenhum ID duplicado, nenhuma referência ausente, nenhum link externo e nenhum filtro.
- O QR code foi lido no HQ, no Preview e numa redução para 900 px. Ele leva para **https://tneve.com.br**, e não para tneve.app; o destino não foi alterado.

## Limitações
- **Perspectiva:** SVG e Figma não têm transformação em perspectiva. Por isso o celular deitado e o mapa da tela são imagens; a interface plana e editável está em `assets/interface/`.
- **Pins 3D:** são renderizações em imagem (PNG). Nos arquivos `.svg` eles estão apenas embutidos.
- **Figma:** a importação no Figma não foi testada.
- **Interface:** a interface é ilustrativa e não mostra eventos reais nem nomes pessoais. O badge da App Store é o do arquivo do Figma, em inglês.
- **Impressão:** a peça ainda não está pronta para impressão. Falta confirmar com a gráfica sangria, perfil de cor e resolução mínima.

Mapa: © OpenFreeMap © OpenMapTiles © OpenStreetMap contributors.
