# Help! Smart, versão portfólio

Projeto conceitual de design e código por Felipe Boemo.

HTML, CSS e JavaScript puros, sem etapa de build: o GitHub Pages serve a pasta como está.

| Arquivo | O que faz |
| --- | --- |
| `index.html` | Conteúdo |
| `style.css` | Cores, escala tipográfica (5 tamanhos) e layout, com as variáveis no topo |
| `js/hero.js` | Foto viva: shader WebGL que mistura quatro luzes, o brilho da tela e a profundidade |
| `js/desmonte.js` | Celular desmontado, 90 quadros ligados à rolagem |
| `js/site.js` | Rolagem com inércia, textos por máscara, menu e montagem da mensagem do WhatsApp |
| `js/pecas.js` | Posição de cada peça em cada quadro (gerado) |
| `vendor/` | GSAP, ScrollTrigger, SplitText e Lenis, servidos localmente |
| `fontes-3d/` | Scripts Python/Blender que geraram todas as imagens |

Para ver no computador, use um servidor local (extensão Live Server do VS Code ou `npx serve`).
Aberto direto do disco, o navegador bloqueia o WebGL e o hero vira uma foto parada.
