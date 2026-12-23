// El huevo eclosiona: huevo → cría → una de las tres formas, al azar y sin repetir la anterior.
const FORMAS = [
  ['kabuto', 'Kabuto eléctrico', 'Resuelve casi todo. Lo demás lo electrocuta.'],
  ['komainu', 'Komainu dientes de sable', 'Guarda la puerta de producción.'],
  ['oni', 'Oni motero', 'Llega tarde, pero hace ruido.'],
];
const boton = document.getElementById('huevo');
const img = boton.querySelector('img');
const texto = document.getElementById('quien');
const quieto = matchMedia('(prefers-reduced-motion: reduce)');
const espera = ms => new Promise(r => setTimeout(r, quieto.matches ? 0 : ms));
let anterior = -1;
let ocupado = false;

const poner = (n, alt) => { img.src = `img/${n}.svg`; img.alt = alt; };

boton.addEventListener('click', async () => {
  if (ocupado) return;
  ocupado = true;
  let i;
  do i = Math.floor(Math.random() * FORMAS.length); while (i === anterior);
  anterior = i;
  const [archivo, nombre, frase] = FORMAS[i];
  poner('huevo', 'El huevo se mueve');
  boton.className = 'tiembla';
  await espera(1200);
  poner('cria', 'Una cría rosa');
  boton.className = '';
  await espera(1100);
  boton.className = 'tiembla';
  await espera(700);
  poner(archivo, `${nombre}. Púlsalo para probar con otro huevo`);
  boton.className = 'brilla';
  await espera(250);
  boton.className = '';
  texto.textContent = `${nombre}. ${frase}`;
  ocupado = false;
});

const pausa = document.getElementById('pausa');
pausa.addEventListener('click', () => {
  const quieta = document.documentElement.classList.toggle('quieto');
  pausa.textContent = quieta ? 'Seguir con las animaciones' : 'Parar animaciones';
});
