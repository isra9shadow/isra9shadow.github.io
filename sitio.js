// Filtro de proyectos. Sin JavaScript se ven todos.
const filtros = document.getElementById('filtros');
if (filtros) {
  const filas = [...document.querySelectorAll('#lista > li')];
  filtros.hidden = false;
  filtros.addEventListener('click', ({ target }) => {
    const boton = target.closest('button');
    if (!boton) return;
    const { area } = boton.dataset;
    for (const b of filtros.children) b.setAttribute('aria-pressed', b === boton);
    for (const f of filas) f.hidden = area !== '' && !f.dataset.areas.split('|').includes(area);
    document.getElementById('cuenta').textContent = `${filas.filter(f => !f.hidden).length} proyectos`;
  });
}

// El becario digital: huevo, cría y una forma al azar, sin repetir la anterior.
const huevo = document.getElementById('huevo');
if (huevo && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const formas = ['kabuto', 'komainu', 'oni'];
  let paso = 0;
  let ultima = '';
  for (const n of ['cria', ...formas]) new Image().src = `img/${n}.svg`;
  setInterval(() => {
    paso = (paso + 1) % 3;
    if (paso === 2) {
      const otras = formas.filter(f => f !== ultima);
      ultima = otras[Math.floor(Math.random() * otras.length)];
    }
    huevo.style.backgroundImage = `url(img/${['huevo', 'cria', ultima][paso]}.svg)`;
  }, 3000);
}

// Para quien abre la consola
console.log(`%c
  /\\_/\\
 ( o.o )   ¿Buscando errores? Taro también.
  > ^ <    Prueba: mei()  taro()  pizza()  contratar()`, 'color:#ff8fb8;font-family:monospace;font-weight:bold');
Object.assign(window, {
  mei: () => 'Mei ha revisado tu código. Se ha sentado encima. Aprobado con pelos.',
  taro: () => 'Taro ha desconectado un cable. Dice que ya estaba así.',
  pizza: () => 'La pizza gana. Siempre.',
  contratar: () => 'sudo contratar israel  ->  https://www.linkedin.com/in/israelmp92/',
});

// Arriba, arriba, abajo, abajo...
const truco = 'ArrowUp ArrowUp ArrowDown ArrowDown ArrowLeft ArrowRight ArrowLeft ArrowRight b a';
let teclas = [];
addEventListener('keydown', ({ key }) => {
  teclas = [...teclas, key.length === 1 ? key.toLowerCase() : key].slice(-10);
  if (teclas.join(' ') !== truco) return;
  console.log('30 vidas extra. Úsalas en producción con cuidado.');
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  for (let i = 0; i < 60; i++) {
    const p = document.createElement('span');
    p.className = 'petalo';
    p.style.left = `${Math.random() * 98}vw`;
    document.body.append(p);
    p.animate({ transform: ['none', `translate(${Math.random() * 160 - 80}px, 110vh) rotate(360deg)`] }, { duration: 4000 + Math.random() * 4000, delay: Math.random() * 1500, easing: 'steps(40)' }).onfinish = () => p.remove();
  }
});
