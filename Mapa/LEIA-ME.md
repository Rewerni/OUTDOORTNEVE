# TNEVE — Outdoor 9 × 3 m — "O mapa ganha vida"

Versão independente; V1, V2 e V3 não foram alteradas. Prancheta de 9000 × 3000 un. (1 un. = 1 mm).

## Base: seu arquivo do Figma (Frame 6)
Preservados do seu SVG: logo, pílula com site e Instagram, card do QR com "BAIXE O APP", card "Aponte a câmera…", badges App Store e Google Play, pin rosa, ícones 3D de música e gastronomia, mockup do celular, fundo e ondas.
Os textos, que vieram em curvas do Figma, foram refeitos como texto editável em Poppins, nas mesmas posições. A sobreposição com as curvas originais ficou entre 97,6% e 99,7%.
Saiu desta versão: a fotografia grande, a fita ciano da borda da foto e a cápsula "Perto de você".

## Cards de experiência
No lugar das cápsulas entraram dois cards 3D bem arredondados, "Eventos" e "Lugares". Cada um tem foto, ícone colorido e rótulo em texto editável, com espessura e sombra sobre o mapa.

## Mapa
- Mapa vetorial real de Maceió (OpenFreeMap, base OpenMapTiles/OpenStreetMap) em perspectiva de 40°, com cores da marca e sem rótulos automáticos. Aparecem Ponta Verde, Pajuçara e Jatiúca.
- Gerado com 5400 × 3000 px, ou seja, 1 px por mm na peça.
- Os rótulos dos bairros e a atribuição obrigatória estão em texto editável.

## Pendências antes da impressão
1. **QR code**: o arquivo do Figma aponta para `https://tneve.com.br`; foi validado na arte final, inclusive a 900 px de largura. Troque o QR se o destino for `tneve.app`.
2. **Gráfica**: confirmar sangria, perfil de cor e resolução mínima.
3. **Celular**: o mockup do Figma é uma imagem de ~0,75 px/mm na escala da peça.
4. **Figma**: a importação não foi testada aqui. A sombra do celular usa o filtro exportado pelo próprio Figma; o resto não usa filtros.

## Estrutura de grupos
01 Fundo · 02 Grafismos orgânicos · 03 Mapa expandido (sombra, espessura, mapa, tratamento de cor, borda, rótulos, atribuição) · 04 Sombras dos pins · 05 Logo · 06 Site e Instagram · 07 Headline · 08 QR code · 09 CTA · 10 Card download · 11 Badges · 12 Smartphone · 13 Pin 3D saindo da tela · 14 Trajetos · 15 Ícone musical · 16 Pins 3D no mapa · 17 Cards de experiência (foto + ícone + rótulo) · 19 Ícone gastronomia · 20 Pin rosa · 21 Acento amarelo

## Elementos independentes (`assets/elementos-3d`)
Superfície do mapa 2.5D; pins 3D rosa, petróleo, amarelo e ciano; cards 3D "Eventos" e "Lugares". Cada um em SVG e PNG.

As fotografias dos cards são recortes das fotos que já estavam no projeto, sem nomes, datas ou eventos reais.
