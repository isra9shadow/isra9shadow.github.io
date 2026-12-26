// Para quien abre la consola
console.log(String.raw`%c
  /\_/\
 ( o.o )   ¿Buscando errores? Taro también.
  > ^ <    Prueba: mei()  taro()  pizza()  sudo()  peso()  contacto()`, 'color:#ff8fb8;font-family:monospace;font-weight:bold');
Object.assign(window, {
  mei: () => 'Mei ha revisado tu código. Se ha sentado encima. Aprobado con pelos.',
  taro: () => 'Taro ha desconectado un cable. Dice que ya estaba así.',
  pizza: () => 'La pizza gana. Siempre.',
  sudo: () => 'Mei no está en el fichero sudoers. Se ha informado del incidente a Taro.',
  peso: () => {
    const { transferSize: b } = performance.getEntriesByType('navigation')[0];
    if (!b) {
      return 'Esta página ha salido de la caché. Mei también se mueve lo justo.';
    }
    return `Esta página ha viajado en ${(b / 1024).toFixed(1)} KB, con estilos, dibujos y script dentro. Mei pesa bastante más.`;
  },
  contacto: () => 'https://www.linkedin.com/in/israelmp92/',
});

// Para quien prueba cosas raras en la dirección. Se mira, no se ejecuta ni se escribe en ningún sitio.
if (/(<|%3c)script|union.{1,3}select|\.\.(\/|%2f)|('|%27)(\s|\+|%20)*or\b/i.test(location.search + location.hash)) {
  console.log('Ataque recibido. Daños: 0 bases de datos, porque no hay. Taro ha tirado un vaso, pero eso ya lo iba a hacer.');
}

// Arriba, arriba, abajo, abajo...
const truco = 'ArrowUp ArrowUp ArrowDown ArrowDown ArrowLeft ArrowRight ArrowLeft ArrowRight b a';
const PASOS = truco.split(' ').length;
const PETALOS = 60;
const ANCHO_VW = 98;
const DERIVA_PX = 80;
const CAIDA_MS = 4000;
const RETRASO_MS = 1500;
let teclas = [];
addEventListener('keydown', ({ key }) => {
  // Con Mayús puesta llegan «B» y «A»; las flechas se quedan como están.
  teclas = [...teclas, key.replace(/^.$/, letra => letra.toLowerCase())].slice(-PASOS);
  if (teclas.join(' ') !== truco) {
    return;
  }
  console.log('30 vidas extra. Úsalas en producción con cuidado.');
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    return;
  }
  for (let i = 0; i < PETALOS; i++) {
    const p = document.createElement('span');
    p.className = 'petalo';
    p.style.left = `${Math.random() * ANCHO_VW}vw`;
    document.body.append(p);
    p.animate({ transform: ['none', `translate(${(Math.random() * 2 - 1) * DERIVA_PX}px, 110vh) rotate(360deg)`] }, { duration: (1 + Math.random()) * CAIDA_MS, delay: Math.random() * RETRASO_MS, easing: 'steps(40)' }).onfinish = () => p.remove();
  }
});
