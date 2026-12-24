// Para quien abre la consola
console.log(`%c
  /\\_/\\
 ( o.o )   ¿Buscando errores? Taro también.
  > ^ <    Prueba: mei()  taro()  pizza()  sudo()  peso()  contacto()`, 'color:#ff8fb8;font-family:monospace;font-weight:bold');
Object.assign(window, {
  mei: () => 'Mei ha revisado tu código. Se ha sentado encima. Aprobado con pelos.',
  taro: () => 'Taro ha desconectado un cable. Dice que ya estaba así.',
  pizza: () => 'La pizza gana. Siempre.',
  sudo: () => 'Mei no está en el fichero sudoers. Se ha informado del incidente a Taro.',
  peso: () => {
    const { transferSize: b } = performance.getEntriesByType('navigation')[0];
    return b ? `Esta página ha viajado en ${(b / 1024).toFixed(1)} KB, con estilos, dibujos y script dentro. Mei pesa bastante más.` : 'Esta página ha salido de la caché. Mei también se mueve lo justo.';
  },
  contacto: () => 'https://www.linkedin.com/in/israelmp92/',
});

// Para quien prueba cosas raras en la dirección. Se mira, no se ejecuta ni se escribe en ningún sitio.
if (/(<|%3c)script|union.{1,3}select|\.\.(\/|%2f)|('|%27)(\s|\+|%20)*or\b/i.test(location.search + location.hash)) {
  console.log('Ataque recibido. Daños: 0 bases de datos, porque no hay. Taro ha tirado un vaso, pero eso ya lo iba a hacer.');
}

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
