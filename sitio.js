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
