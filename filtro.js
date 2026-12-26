// Filtro de proyectos. Sin JavaScript se ven todos.
const filtros = document.getElementById('filtros');
if (filtros) {
  const filas = [...document.querySelectorAll('#lista > li')];
  filtros.hidden = false;
  filtros.addEventListener('click', ({ target }) => {
    const boton = target.closest('button');
    if (!boton) {
      return;
    }
    const { area } = boton.dataset;
    for (const b of filtros.children) {
      b.setAttribute('aria-pressed', b === boton);
    }
    for (const f of filas) {
      f.hidden = area !== '' && !f.dataset.areas.split('|').includes(area);
    }
    document.getElementById('cuenta').textContent = `${filas.filter(f => !f.hidden).length} proyectos`;
  });
}
