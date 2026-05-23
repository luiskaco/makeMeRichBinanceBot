# 🚀 Guía del Bot para No-Traders

## ¿Cómo me hace ganar dinero este Bot?

Si no sabes nada de trading, no te preocupes. Este bot está diseñado para hacer algo muy simple que los humanos hacemos mal: **comprar barato y vender caro de forma disciplinada.**

---

### 1. La Analogía del Supermercado 🍎

Imagina que eres un comerciante de manzanas.

* Sabes que el precio de la manzana normalmente sube y baja entre **$90 y $110**.
* En lugar de comprar todas las manzanas de golpe, pones una "red" de ayudantes en el mercado:
  * Un ayudante compra si la manzana baja a **$95**.
  * Otro ayudante la vende en cuanto sube a **$100**.
  * Otro ayudante vuelve a comprar si baja a **$95** otra vez.

**Eso es el Grid Trading:** El bot aprovecha que el precio de Bitcoin nunca sube en línea recta, sino que "zigzaguea". Cada vez que el precio baja un poquito, compra; cada vez que sube un poquito, vende esa parte y se queda con la ganancia.

---

### 2. ¿Qué significan los botones que ves? 🎛️

* **Precio Mínimo y Máximo:** Es el "estadio" donde quieres que juegue el bot. Si el precio de Bitcoin se sale de este rango, el bot se queda quieto y espera a que el precio vuelva a entrar.
* **Niveles del Grid:** Es cuántas "trampas" quieres poner.
  * *Pocos niveles:* Espera a movimientos grandes para ganar dinero.
  * *Muchos niveles:* Atrapa cada pequeño centavo de movimiento, pero necesitas repartir más tu dinero.
* **Stop Loss (Cierre de Seguridad):** Es tu "paracaídas". Si el precio baja de este nivel, el bot vende todo y se apaga para que no pierdas más si el mercado sigue cayendo.
* **Take Profit (Cierre de Ganancia):** Es tu "meta". Si el precio sube hasta aquí, el bot cobra todas las ganancias y se detiene, dándote la victoria.
* **Capital Total:** Es el dinero que le das al bot para que trabaje. **Regla de oro:** Nunca uses dinero que necesites para pagar la renta.

---

### 3. Aritmético vs. Geométrico (¿Cuál elegir?) 🧠

Esta es la parte "inteligente" de tu bot.

* **Grid Aritmético (El Clásico):** Las órdenes se ponen a la misma distancia en dólares (ej: cada $100). Es ideal si el rango es pequeño y crees que el precio no se moverá demasiado.
* **Grid Geométrico (El Profesional):** Las órdenes se ponen a la misma distancia **porcentual** (ej: cada 1%). Esto es mejor porque, sin importar si el precio sube o baja mucho, tu ganancia por cada operación siempre será la misma en proporción. Es la opción recomendada para la mayoría.

---

### 4. El Gráfico (Tu Mapa de Guerra) 📊

En el gráfico verás:

* **Líneas Verdes:** Son órdenes de compra "puestas". Si el precio las toca, el bot compra automáticamente.
* **Líneas Rojas:** Son órdenes de venta. Si el precio sube y las toca, el bot vende lo que compró antes y te entrega tu ganancia.

---

### 4. ¿Cómo ganar con éxito? 🏆

1. **Busca estabilidad:** Este bot es más feliz cuando el precio se mueve de lado (lateral), subiendo y bajando en el mismo rango.
2. **No seas impaciente:** El bot gana dinero "gota a gota". Cada operación te da un poquito, pero al final del mes, todas esas gotas llenan el vaso.
3. **Usa el "Modo Simulación":** Prueba tus ideas con dinero de juguete primero. Cuando veas que tu estrategia funciona, recién ahí pasa al modo Real.

---

### 5. ¿Qué riesgos hay? ⚠️

* **Si el precio sube demasiado:** El bot venderá todo, se quedará con la ganancia y dejará de operar hasta que el precio baje o tú cambies el rango.
* **Si el precio baja demasiado:** El bot comprará todo lo que pueda y se quedará "atrapado" con Bitcoin esperando a que el precio vuelva a subir para vender.

**¡Felicidades! Ya sabes más que el 90% de la gente que intenta hacer trading sin un plan.** 🤖📈

Nota

En el código del proyecto (específicamente en `backend/bot/strategy.py`), tienes programados exactamente **tres métodos** para armar la red (grid):

1. **Aritmético** (Distancia fija en dólares)
2. **Geométrico** (Distancia fija en porcentaje)
3. **Fibonacci** (Basado en zonas de soporte/resistencia matemáticas)

No hay uno que dé "más rendimiento" de forma absoluta, ya que **depende completamente de cómo se esté comportando el mercado en ese momento**. Aquí te explico cuál te dará más dinero según la situación:

### 1. Geométrico (El más consistente y recomendado) 📈

**Cuándo da más rendimiento:** En **mercados muy volátiles** o con una **tendencia alcista fuerte**.

* **¿Por qué?** Porque la distancia entre las órdenes es un porcentaje fijo (ej: 1%). Si el precio de Bitcoin sube de $60,000 a $70,000, los brincos en dólares son más grandes, pero tu ganancia porcentual por cada ciclo se mantiene intacta. Es excelente a largo plazo porque reinvierte el valor proporcionalmente. El propio documento `TRADING_PARA_TODOS.md` lo cataloga como el método "Profesional".

### 2. Aritmético (El clásico) ⚖️

**Cuándo da más rendimiento:** En mercados **laterales** (cuando el precio está aburrido, subiendo y bajando en un canal muy estrecho).

* **¿Por qué?** Al mantener la misma distancia en dólares (ej: una orden cada $100), si el precio se queda rebotando entre $60,000 y $61,000, un grid aritmético ejecutará muchísimas más órdenes rápidas que uno geométrico. Ganas poco por orden, pero por puro volumen de operaciones (muchos ciclos en poco tiempo) sacarás el mayor rendimiento en este escenario.

### 3. Fibonacci (El avanzado / francotirador) 🎯

**Cuándo da más rendimiento:** En **cambios de tendencia** o caídas profundas donde el precio "rebota".

* **¿Por qué?** A diferencia de los otros dos, este método no pone órdenes a la misma distancia. Las concentra en los niveles de retroceso matemáticos (23.6%, 38.2%, 61.8%). En el trading institucional, los bots de alta frecuencia suelen comprar en estas zonas. Si Bitcoin da un "latigazo" hacia abajo y toca exactamente una línea de Fibonacci para luego rebotar con fuerza, este grid te dará **el mayor rendimiento explosivo**, porque atrapará el precio justo en el suelo técnico. Sin embargo, si el mercado no respeta esos niveles, el bot podría quedarse esperando sin operar.

### Resumen: ¿Cuál elegir para ganar más?

* Si no quieres complicarte la vida y vas a dejar el bot corriendo por semanas/meses: **Geométrico**.
* Si el mercado está muy tranquilo, aburrido y moviéndose de lado en un rango pequeño: **Aritmético**.
* Si sabes un poco de análisis técnico, ves que el precio está cayendo fuerte y quieres cazar los "rebotes" milimétricos: **Fibonacci**.
